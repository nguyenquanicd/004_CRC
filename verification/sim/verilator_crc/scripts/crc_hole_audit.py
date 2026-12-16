"""Diagnostic audit of zero-hit CRC points, independent of the functional oracle.

This audits the retained RTL baseline and classifies raw points. No points are
removed and no waiver is granted.
"""
import argparse
import collections
import json
from pathlib import Path
import re

from run_crc import atomic_json


REF_BRANCHES = {
    ("m_crc_serial.sv", 93): "REF_OUT",
    ("m_crc_initial_value.sv", 113): "REF_OUT",
    ("m_crc_initial_value.sv", 130): "REF_IN",
    ("m_crc_parallel.sv", 107): "REF_IN",
    ("m_crc_parallel.sv", 137): "REF_OUT",
    ("m_crc_parallel_crcw.sv", 122): "REF_OUT",
    ("m_crc_parallel_crcw.sv", 162): "REF_IN",
    ("m_crc_parallel_full.sv", 149): "REF_OUT",
    ("m_crc_parallel_full.sv", 164): "REF_IN",
}


def chunk_settled_bounds(cfg):
    """Enumerate boundary values from the audited chunk RTL (lines 135–174, 181–215)."""
    data, chunk = cfg["data"], cfg["chunk"]
    values = collections.defaultdict(lambda: {0})
    for byte_count in range(data // 8 + 1):
        bit_count = 8 * byte_count
        values["w_valid_byte_cnt"].add(byte_count)
        values["w_valid_bit_cnt"].add(bit_count)
        for first in range(0, max(bit_count, 1), chunk):
            values["reg_chunk_idx"].add(first)
            values["w_bit_ord"].add(first + chunk - 1)
            if bit_count == 0:
                continue
            last = min(first + chunk - 1, bit_count - 1)
            byte = data // 8 - 1 - last // 8
            bit = last % 8
            index = 8 * byte + (bit if cfg["refin"] else 7 - bit)
            values["w_byte_idx"].add(byte)
            values["w_bit_in_byte"].add(bit)
            values["w_data_idx"].add(index)
    return values


def assess(point, configs, bounds):
    f, line, kind, desc = point["f"], int(point["l"]), point["t"], point["o"]
    entries = [configs[c] for c in point["configurations"]]
    param = REF_BRANCHES.get((f, line))
    if param and kind == "branch":
        name = "refin" if param == "REF_IN" else "refout"
        if desc in ("if", "else") and all(bool(c[name]) != (desc == "if") for c in entries):
            return "unreachable", f"{param} fixes the other branch at elaboration."
    if f == "m_crc_parallel_full.sv" and kind == "line" and line in (96, 102, 103):
        if all(c["refin"] == 0 for c in entries):
            return "unreachable", "f_reflect_word is called only when REF_IN=1 (line 164)."
    if f == "m_crc_initial_value.sv" and line in (79, 149, 197):
        if all(c["data"] == 8 for c in entries):
            return "unreachable", "Single-byte input keeps reg_byte_idx=0; the next-byte paths at lines 149 and 197 are bypassed."
    if f == "m_crc_parallel_crcw.sv" and kind == "toggle":
        match = re.fullmatch(r"(\w+)\[(\d+)\]:([01])->([01])", desc)
        if match:
            name, bit, _, _ = match.groups()
            bits = {c["name"]: sorted({(value >> int(bit)) & 1
                                       for value in bounds[c["name"]].get(name, set())})
                    for c in entries}
            if bits and all(len(states) == 1 for states in bits.values()):
                return "unreachable", "Exhaustive settled-value bound at the legal byte counts and chunk offsets. " + str(bits)
    return "open", "A legal scenario or a reachability proof is still required."


def run(coverage, catalog):
    configs = {item["name"]: item for path in catalog for item in json.loads(path.read_text())}
    bounds = {c["name"]: chunk_settled_bounds(c) for c in configs.values() if c["method"] == 3}
    uncovered = json.loads((coverage / "uncovered.json").read_text())
    diagnosed = []
    for point in uncovered:
        status, reason = assess(point, configs, bounds)
        diagnosed.append(dict(point, disposition=status, rationale=reason))
    atomic_json(coverage / "uncovered_audit.json", diagnosed)
    counts = collections.Counter((item["t"], item["disposition"]) for item in diagnosed)
    for (metric, status), count in sorted(counts.items()):
        print(f"{metric}: {count} {status}")
    for item in diagnosed:
        if item["disposition"] == "open":
            print(f'{item["f"]}:{item["l"]} {item["o"]} {item["configurations"]}')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coverage", type=Path)
    parser.add_argument("catalog", type=Path, nargs="+")
    args = parser.parse_args()
    run(args.coverage, args.catalog)
