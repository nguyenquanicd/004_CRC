"""Report Verilator raw points and functional bins from accepted CRC run receipts."""
import argparse
import collections
import json
from pathlib import Path
import re
import sys

from run_crc import SIM, atomic_json, digest, invoke, paths

RECORD = re.compile(r"^C '(.*)' (\d+)$")
CASE_BINS = {
    "t_crc_duplex": {"crc", "match", "mismatch", "stalled_final_0", "stalled_final_1",
                     "result_retire_0", "result_retire_1", "result_hold_0", "result_hold_1",
                     "peer_progress_0", "peer_progress_1", "one_beat_0", "one_beat_1",
                     "multi_beat_0", "multi_beat_1"},
    "t_crc_options": {"crc", "match", "mismatch", "one_beat_0", "one_beat_1",
                      "multi_beat_0", "multi_beat_1"},
    "t_crc_reset": {"crc", "match", "mismatch", "reset_idle", "reset_active",
                    "reset_gen_pending", "reset_check_pending", "post_reset_init",
                    "result_hold_0", "result_hold_1"},
}
SUPPLEMENTAL = {"line", "branch", "expr", "toggle"}


def verified_receipt(path, receipt):
    for name, sha256 in receipt["hashes"].items():
        if digest(path / name) != sha256:
            raise ValueError(f"receipt mismatch {path / name}")


def read_points(path, dut_names):
    for line in path.read_text(encoding="latin-1").splitlines():
        if not line.startswith("C "):
            continue
        match = RECORD.fullmatch(line)
        if not match:
            raise ValueError(f"malformed raw coverage record from {path}")
        raw, count = match.groups()
        fields = dict(item.split("\x02", 1) for item in raw.split("\x01") if item)
        if Path(fields["f"]).name in dut_names:
            yield raw, fields, int(count)


def count_points(rows):
    result = collections.defaultdict(lambda: [0, 0])
    for _, fields, count in rows:
        item = result[fields["t"]]
        item[0] += count > 0
        item[1] += 1
    return dict(sorted(result.items()))


def aggregate(points):
    return [(raw, fields, count) for raw, (fields, count) in points.items()]


def display(counts):
    return " · ".join(f"{k} {hit}/{total} ({100*hit/total:.2f}%)"
                      for k, (hit, total) in counts.items())


def expected_cases(config):
    c = config["method"]
    if config["name"] == f"M{c}":
        return ("t_crc_duplex",)
    if config["name"] == f"M{c}R11":
        return ("t_crc_options", "t_crc_reset")
    return ("t_crc_options",)


def functional(catalog, results):
    observed = collections.defaultdict(set)
    for row in results:
        if row["result"] == "pass" and row.get("fault") == "-":
            observed[row["config"], row["case"]].update(row["bins"])
    checks = []
    for c in catalog:
        for case in expected_cases(c):
            bins = set(CASE_BINS[case])
            if case != "t_crc_reset":
                lanes = max(1, c["data"] // 8)
                bins.update(f"prefix_{channel}_{count}" for channel in (0, 1)
                            for count in range(1, lanes + 1))
            for bin_id in sorted(bins):
                checks.append({"config": c["name"], "case": case, "bin": bin_id,
                               "hit": bin_id in observed[c["name"], case]})
    return checks


def load_results(campaign):
    results = json.loads((campaign / "results.json").read_text())
    reset_results = campaign / "reset_extension/results.json"
    if reset_results.is_file():
        results.extend(json.loads(reset_results.read_text()))
    return results


def run(campaign, supplements=()):
    inputs = json.loads((campaign / "snapshot.json").read_text())["catalog"]
    catalog = json.loads((campaign / "configs.json").read_text())
    results = load_results(campaign)
    reset_results = campaign / "reset_extension/results.json"
    for extra in supplements:
        candidate = json.loads((extra / "snapshot.json").read_text())["catalog"]
        if {k: v for k, v in inputs.items() if k.startswith(("rtl/", "tb/", "models/"))} != {
                k: v for k, v in candidate.items() if k.startswith(("rtl/", "tb/", "models/"))}:
            raise ValueError(f"Incompatible RTL or oracle baseline: {extra}")
        results.extend(load_results(extra))
        existing = {c["name"] for c in catalog}
        catalog.extend(c for c in json.loads((extra / "configs.json").read_text())
                       if c["name"] not in existing)
    dut_names = {Path(name).name for name in inputs if name.startswith("rtl/") and name.endswith(".sv")}
    sources = []
    observed = {}
    per_scope = collections.defaultdict(dict)
    for row in results:
        if row["result"] != "pass" or row.get("fault") != "-":
            continue
        db = Path(row["coverage"])
        verified_receipt(db.parent, row)
        sources.append(db)
        for raw, fields, count in read_points(db, dut_names):
            # Coverage is unioned by point ID and instance, and counted once even
            # when multiple tests/configurations execute the exact same point.
            for sink in (observed, per_scope[row["config"], fields.get("h", "")]):
                prior = sink.get(raw, (fields, 0))[1]
                sink[raw] = fields, max(count, prior)
    if not sources:
        raise ValueError("No accepted simulation coverage")
    tag = "coverage_final" if supplements else "coverage_with_reset_extension" if reset_results.is_file() else "coverage"
    output = campaign / tag
    output.mkdir()
    _, coverage, _, env = paths()
    invoke([coverage, "--write", output / "merged.dat", *sources],
           output / "merge.log", SIM, env, 120)
    merged = list(read_points(output / "merged.dat", dut_names))
    if {k: n > 0 for k, (_, n) in observed.items()} != {k: n > 0 for k, _, n in merged}:
        raise ValueError("verilator_coverage merge and source-bound point union disagree")
    all_counts = count_points(merged)
    source_points = {}
    for _, fields, count in merged:
        identity = tuple((k, v) for k, v in sorted(fields.items()) if k != "page")
        prior = source_points.get(identity, (fields, 0))[1]
        source_points[identity] = fields, max(count, prior)
    source_union = [(str(k), f, n) for k, (f, n) in source_points.items()]
    source_counts = count_points(source_union)
    atomic_json(output / "uncovered_source_union.json", [f for _, f, n in source_union if n == 0])
    absent = sorted(SUPPLEMENTAL.difference(all_counts))
    uncovered = [dict(f, configurations=sorted({c for c, h in per_scope
                                                 if raw in per_scope[c, h]}))
                 for raw, f, count in merged if count == 0]
    scopes = [{"config": c, "instance": h, "metrics": count_points(aggregate(points))}
              for (c, h), points in sorted(per_scope.items())]
    bins = functional(catalog, results)
    hits = sum(x["hit"] for x in bins)
    atomic_json(output / "summary.json", {"raw_metrics": all_counts, "source_point_union": source_counts,
                "instrumented_but_absent": absent,
                "fsm_metrics": {t: n for t, n in all_counts.items() if t.startswith("fsm")},
                "functional": {"hit": hits, "total": len(bins)}, "passing_databases": len(sources),
                "excluded_points": 0,
                "raw_100_percent": all(hit == total for hit, total in all_counts.values())})
    atomic_json(output / "functional_bins.json", bins)
    atomic_json(output / "uncovered.json", uncovered)
    atomic_json(output / "per_instance.json", scopes)
    md = ["# Verilator coverage", "", "| Metric | Hit | Raw points | Coverage |",
          "|---|---:|---:|---:|"]
    md += [f"| {t} | {hit} | {total} | {100*hit/total:.2f}% |" for t, (hit, total) in all_counts.items()]
    md += ["", "Source-point union across elaborated specializations, retaining tool hierarchy names.",
           "", "| Metric | Hit | Source points | Coverage |", "|---|---:|---:|---:|"]
    md += [f"| {t} | {hit} | {total} | {100*hit/total:.2f}% |" for t, (hit, total) in source_counts.items()]
    if not any(t.startswith("fsm") for t in all_counts):
        md += ["", "Verilator emitted no FSM points for the instrumented DUT."]
    md += ["", f"Measured functional simulation bins **{hits}/{len(bins)}**.",
           "", "Functional scope is the measured C++ testcase catalog. Static obligations and"
           " human-approved closure are reported separately.",
           "", "## Per configuration and instance", "", "| Config | Instance | Metrics |",
           "|---|---|---|"]
    for scope in scopes:
        md.append(f'| {scope["config"]} | {scope["instance"]} | {display(scope["metrics"])} |')
    md += ["", "## Functional holes", ""]
    md += [f'- {b["config"]} {b["case"]} {b["bin"]}' for b in bins if not b["hit"]]
    (output / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(display(all_counts))
    print(f"Functional simulation bins: {hits}/{len(bins)}")
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--supplement", action="append", type=Path, default=[])
    args = parser.parse_args()
    run(args.campaign.resolve(), [p.resolve() for p in args.supplement])
