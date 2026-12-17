"""Reconcile source-bound legacy Verilator points with the reviewed RTL invariants."""

import argparse
import collections
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re

from crc_coverage import expected_cases, functional, load_results, read_points, verified_receipt
from crc_hole_audit import chunk_settled_bounds
from run_crc import IP, SEEDS, atomic_json, configs as legacy_configs, digest


RTL_MANIFEST_SHA256 = "310a5a71c5ae6ddb9ca013394befd7ca7df8f404fd093c7d81b22199e5e3a4ab"
SPEC = "spec/CRC_Design_Specification.md"
REFLECTION = {
    ("m_crc_serial.sv", 94): "refout",
    ("m_crc_initial_value.sv", 114): "refout",
    ("m_crc_initial_value.sv", 131): "refin",
    ("m_crc_parallel.sv", 108): "refin",
    ("m_crc_parallel.sv", 138): "refout",
    ("m_crc_parallel_crcw.sv", 123): "refout",
    ("m_crc_parallel_crcw.sv", 163): "refin",
    ("m_crc_parallel_full.sv", 195): "refout",
    ("m_crc_parallel_full.sv", 212): "refin",
}
SW_ENABLE = "((PARA_SW_CFG != 32'sh0)==1) => 1"
M4_SW_POINTS = {
    *((line, "expr", SW_ENABLE) for line in (101, 104, 107, 110, 212)),
    *((line, "branch", "cond_then") for line in (102, 105, 108, 110)),
    (175, "branch", "else"),
    (175, "expr", "((PARA_SW_CFG == 32'sh0)==0 && (aug_idx < i_width)==0) => 0"),
    (175, "expr", "((aug_idx < i_width)==1) => 1"),
    (201, "branch", "if"),
    (228, "line", "if"),
    (228, "expr", "((PARA_SW_CFG != 32'sh0)==1 && i_job_start==1) => 1"),
    (249, "expr", "((PARA_SW_CFG != 32'h0)==1 && i_job_start==1) => 0"),
}
M4_TIED_PORTS = {
    "i_job_start", "i_cfg_width", "i_cfg_poly", "i_cfg_init", "i_cfg_xor",
    "i_cfg_ref_in", "i_cfg_ref_out",
}
TOGGLE = re.compile(r"(?P<signal>\w+)(?:\[(?P<bit>\d+)\])?:[01]->[01]")


def reason(point, config, chunk_bounds):
    file, line, metric, label = point["f"], int(point["l"]), point["t"], point["o"]
    reflect = REFLECTION.get((file, line))
    if reflect and metric == "branch" and label in ("if", "else"):
        if bool(config[reflect]) != (label == "if"):
            param = {"refin": "PARA_CRC_REF_IN", "refout": "PARA_CRC_REF_OUT"}[reflect]
            return f"{param}={config[reflect]} selects the opposite branch in this specialization."

    toggle = TOGGLE.fullmatch(label) if metric == "toggle" else None
    signal = toggle["signal"] if toggle else None
    bit = int(toggle["bit"] or 0) if toggle else 0
    if file == "m_crc_initial_value.sv" and config["data"] == 8:
        if (line == 79 and signal == "reg_byte_idx") or (
            line == 150 and metric in ("branch", "expr")
        ) or (line, metric, label) == (193, "line", "case"):
            return ("One byte lane loads byte index zero (line 206). At the byte boundary, index "
                    "zero asserts w_payload_done (lines 147–153), so the decrement arm is unreachable.")

    if file == "m_crc_parallel_crcw.sv" and toggle:
        # Reset and augmentation clear the chunk index. Non-augmentation starts
        # walk by chunk width below the number of valid bits. Each valid count
        # from one byte through the full beat fits the spec. Including the
        # reset count, all settled offsets are enumerated by chunk_settled_bounds.
        values = chunk_bounds.get(signal, ())
        bits = {(value >> bit) & 1 for value in values}
        if len(bits) == 1:
            return (f"Settled bit {bit} is always {next(iter(bits))} over the reset state, legal byte "
                    "counts and all chunk offsets (lines 136–178 and 181–218).")

    if file == "m_crc_parallel_full.sv":
        if signal in M4_TIED_PORTS:
            return "Both legacy wrappers tie this software port to zero (gen 181–187, check 203–209)."
        if signal and signal in {"w_cfg_shift", "w_cfg_data_bit", "w_cfg_poly", "w_cfg_init", "w_reflect_crc"}:
            value = {"w_cfg_shift": config["width"], "w_cfg_data_bit": 1,
                     "w_cfg_poly": config["poly"], "w_cfg_init": config["init"],
                     "w_reflect_crc": config["refout"]}[signal]
            return (f"This legacy specialization holds {signal} at {value:#x} throughout the run. "
                    "The width port is tied to zero and PARA_SW_CFG=0 selects the static parameters (lines 99–110).")
        if (line, metric, label) in M4_SW_POINTS:
            if line == 175:
                return ("PARA_SW_CFG=0 makes the augmentation guard true, and unsigned aug_idx cannot be "
                        "less than i_width=0 from the tied software port.")
            return "PARA_SW_CFG=0 and the job-start tie keep the software path disabled in both legacy wrappers."
        if metric == "line" and label == "block" and line in (130, 136, 137) and config["refin"] == 0:
            return "The sole call to f_reflect_word (line 213) requires input reflection, disabled here."
    return None


def audit_scope(points, configs):
    limits = {name: chunk_settled_bounds(c) for name, c in configs.items() if c["method"] == 3}
    counts = collections.defaultdict(lambda: {"raw": 0, "hit": 0, "unreachable": 0, "open": 0})
    misses = []
    for field, observations in points.values():
        metric = counts[field["t"]]
        metric["raw"] += 1
        if any(observations.values()):
            metric["hit"] += 1
            continue
        proofs = {name: reason(field, configs[name], limits.get(name, {})) for name in sorted(observations)}
        disposition = "unreachable" if all(proofs.values()) else "open"
        metric[disposition] += 1
        misses.append(dict(field, disposition=disposition, proof_by_configuration=proofs))
    for metric in counts.values():
        metric["coverable_upper_bound"] = metric["raw"] - metric["unreachable"]
    return dict(sorted(counts.items())), misses


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def apply_approval(summary, misses, bins, approval):
    if approval["gate"] != "G5" or not approval["approver"].strip() or not approval["date"].strip():
        raise ValueError("Coverage exclusions require a named, dated G5 approval")
    if approval["rtl_manifest_sha256"] != summary["rtl_manifest_sha256"]:
        raise ValueError("G5 approval applies to a different RTL manifest")
    if approval["audit_sha256"] != json_digest(misses):
        raise ValueError("G5 approval does not match the audited point inventory")
    if approval["functional_bins_sha256"] != json_digest(bins) or not all(b["hit"] for b in bins):
        raise ValueError("Functional bin inventory or results differ from the approved campaign")
    excluded = len(misses["merged"])
    if excluded != approval["excluded_points"] or any(
        p["disposition"] != "unreachable" for points in misses.values() for p in points
    ):
        raise ValueError("Only the approved, unreachable points may be excluded")
    for metrics in summary["metrics"].values():
        for item in metrics.values():
            item["excluded"] = item["unreachable"]
            item["adjusted_total"] = item["raw"] - item["excluded"]
    summary["excluded_points"] = excluded
    summary["approval"] = approval


def collect(campaigns):
    configs, results, baseline = {}, [], None
    for campaign in campaigns:
        snap = read_json(campaign / "snapshot.json")
        source_inputs = {k: v for k, v in snap["catalog"].items()
                         if k.startswith(("rtl/", "tb/", "models/")) or k == SPEC}
        rtl = {k: v for k, v in source_inputs.items() if k.startswith("rtl/")}
        if hashlib.sha256(json.dumps(rtl, sort_keys=True).encode()).hexdigest() != RTL_MANIFEST_SHA256:
            raise ValueError(f"Reachability proof requires a review for the RTL in {campaign}")
        if baseline is not None and source_inputs != baseline:
            raise ValueError(f"RTL, specification or oracle mismatch in {campaign}")
        baseline = source_inputs
        for name, sha256 in source_inputs.items():
            if digest(Path(snap["path"]) / name) != sha256:
                raise ValueError(f"Retained input mismatch in {campaign}: {name}")
            if (name in rtl or name == SPEC) and digest(IP / name) != sha256:
                raise ValueError(f"Current input differs from audited RTL/specification: {name}")
        for config in read_json(campaign / "configs.json"):
            if configs.setdefault(config["name"], config) != config:
                raise ValueError(f"Configuration mismatch: {config['name']}")
        results.extend(load_results(campaign))
    return rtl, configs, results


def run(campaigns, output, approval=None):
    rtl, configs, results = collect(campaigns)
    if configs != {name: asdict(config) for name, config in legacy_configs().items()}:
        raise ValueError("Campaigns do not match the full legacy configuration catalog")
    dut_names = {Path(name).name for name in rtl if name.endswith(".sv")}
    suites = {"merged": {}}
    accepted = set()
    for row in results:
        if row["result"] == "killed" and row["fault"] != "-":
            continue
        if row["result"] != "pass" or row["fault"] != "-":
            raise ValueError(f"Unexpected result: {row}")
        config = row["config"]
        if row["method"] != configs[config]["method"]:
            raise ValueError(f"Method mismatch: {config}")
        key = (config, row["case"], row["seed"])
        if key in accepted:
            raise ValueError(f"Duplicate result: {key}")
        accepted.add(key)
        db = Path(row["coverage"])
        verified_receipt(db.parent, row)
        method = suites.setdefault(f"M{row['method']}", {})
        points = list(read_points(db, dut_names))
        if not points:
            raise ValueError(f"Coverage database has no DUT points: {db}")
        for raw, fields, count in points:
            for scope in (suites["merged"], method):
                _, per_config = scope.setdefault(raw, (fields, {}))
                per_config[config] = per_config.get(config, False) or count > 0

    required = {(name, case, seed) for name, config in configs.items()
                for case in expected_cases(config) for seed in SEEDS}
    missing = required - accepted
    if missing:
        raise ValueError(f"Missing required legacy runs: {sorted(missing)}")
    counts, misses = {}, {}
    for scope, points in sorted(suites.items()):
        counts[scope], misses[scope] = audit_scope(points, configs)
    bins = functional(configs.values(), results)
    summary = {"metrics": counts, "functional": {"hit": sum(b["hit"] for b in bins), "total": len(bins)},
               "passing_databases": len(accepted), "rtl_manifest_sha256": RTL_MANIFEST_SHA256,
               "excluded_points": 0, "campaigns": [str(path) for path in campaigns]}
    if approval is not None:
        apply_approval(summary, misses, bins, approval)
    output.mkdir(parents=True, exist_ok=False)
    atomic_json(output / "summary.json", summary)
    atomic_json(output / "uncovered.json", misses)
    atomic_json(output / "functional_bins.json", bins)
    print(json.dumps(summary, indent=2))
    return int(any(item["open"] for scope in counts.values() for item in scope.values()) or
               any(not b["hit"] for b in bins))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("campaign", nargs="+", type=Path)
    parser.add_argument("--approval", type=Path, help="Apply a G5 approval bound to this audit and bin inventory")
    args = parser.parse_args()
    approval = read_json(args.approval) if args.approval else None
    raise SystemExit(run([p.resolve() for p in args.campaign], args.output.resolve(), approval))
