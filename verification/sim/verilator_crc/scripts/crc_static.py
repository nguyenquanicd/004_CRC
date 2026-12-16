"""Run five positive elaborations, negative parameter cases and RTL coding checks."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import sys

from run_crc import SIM, atomic_json, configs, digest, invoke, paths


LEAVES = ("m_crc_serial", "m_crc_initial_value", "m_crc_parallel",
          "m_crc_parallel_crcw", "m_crc_parallel_full")


def module_cells(node):
    if isinstance(node, list):
        for child in node:
            yield from module_cells(child)
    if isinstance(node, dict):
        if node.get("type") in {"CELL", "DOT CELL"}:
            yield node
        for child in node.values():
            yield from module_cells(child)


def run(campaign, rule_checker):
    snapshot = json.loads((campaign / "snapshot.json").read_text())
    base = Path(snapshot["path"])
    for name, hashed in snapshot["catalog"].items():
        if digest(base / name) != hashed:
            raise RuntimeError(f"Snapshot changed: {name}")
    rtl = base / "rtl"
    source_files = (base / "env/filelists/rtl.f").read_text().splitlines()
    vlt, _, _, env = paths()
    out = campaign / "static"
    out.mkdir()
    rows = []
    for method in range(5):
        cfg = configs()[f"M{method}"]
        d = out / cfg.name
        d.mkdir()
        common = ["--top-module", "m_crc_engine", *cfg.arguments(), *source_files]
        _, text = invoke([vlt, "--lint-only", *common], d / "lint.log", rtl, env, 40,
                         allowed=(0, 1))
        lint = "exit: 0" in text
        hierarchy = d / "hierarchy.json"
        code, _ = invoke([vlt, "--json-only", "--json-only-output", hierarchy, "--Mdir",
                          d, *common], d / "elaboration.log", rtl, env, 40, allowed=(0, 1))
        cells = list(module_cells(json.loads(hierarchy.read_text()))) if code == 0 else []
        # Verilator starts each elaborated module's encoded name with its source
        # definition name. Resolve original definitions instead of reading RTL text.
        selected = [cell for cell in cells if cell.get("origName", "").startswith("u_crc_")]
        names = [cell.get("origName", "") for cell in selected]
        leaf = "u_" + LEAVES[method][2:]
        expected = {"u_crc_gen", "u_crc_check", "u_crc_check_compare", leaf}
        closure = set(names) == expected and names.count(leaf) == 2
        rows.append({"configuration": cfg.name, "valid_elaboration": code == 0,
                     "lint": lint, "hierarchy": closure, "named_crc_cells": names})
    base_cfg = configs()["M2"]
    bad = {
        "method_out_of_range": replace(base_cfg, method=5),
        "crc_width_below_min": replace(base_cfg, width=1),
        "crc_width_above_max": replace(base_cfg, width=33),
        "data_width_zero": replace(base_cfg, data=0),
        "data_width_above_max": replace(base_cfg, data=264),
        "word_width_nonbyte": replace(base_cfg, data=31),
        "word_width_singlebit": replace(base_cfg, data=1),
        "serial_width_nonbit": replace(configs()["M0"], data=8),
        "zero_poly": replace(base_cfg, poly=0),
        "even_poly": replace(base_cfg, poly=6),
        "poly_high_bits": replace(base_cfg, poly=0x107),
        "init_high_bits": replace(base_cfg, init=0x100),
        "xor_high_bits": replace(base_cfg, xor=0x100),
        "refin_out_of_range": replace(base_cfg, refin=2),
        "refout_out_of_range": replace(base_cfg, refout=2),
        "cal_below_min": replace(base_cfg, chunk=1),
        "cal_above_max": replace(base_cfg, chunk=33),
        "chunk_not_crc_width": replace(configs()["M3"], chunk=4),
        "chunk_exceeds_data_width": replace(configs()["M3"], width=16, chunk=16, data=8),
        "chunk_nondivisor": replace(configs()["M3W6D24"], data=32),
        "full_data_narrower_than_crc": replace(configs()["M4"], width=16, data=8),
    }
    for case, cfg in bad.items():
        code, log = invoke([vlt, "--lint-only", "--top-module", "m_crc_engine",
                            *cfg.arguments(), *source_files], out / f"{case}.log",
                           rtl, env, 40, allowed=(0, 1))
        rows.append({"negative_parameter": case, "rejected": bool(code and "m_crc_invalid_config" in log)})
    if rule_checker:
        code, _ = invoke([sys.executable, rule_checker, "check", rtl, "--report", out / "rules.md"],
                         out / "rules.log", base, env, 120, allowed=(0, 1, 2))
        rows.append({"rule_checker": str(rule_checker), "hash": digest(rule_checker), "passed": code == 0})
    atomic_json(out / "results.json", rows)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--rule-checker", type=Path)
    args = parser.parse_args()
    run(args.campaign.resolve(), args.rule_checker.resolve() if args.rule_checker else None)
