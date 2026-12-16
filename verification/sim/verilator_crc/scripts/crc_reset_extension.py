"""Target reset transitions in configurations that used only the original idle reset."""
import argparse
import json
from pathlib import Path

from run_crc import SIM, atomic_json, digest, paths, simulate
from run_crc import Config

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("campaign", type=Path)
args = parser.parse_args()
campaign = args.campaign.resolve()
catalog = json.loads((campaign / "configs.json").read_text())
previous = json.loads((campaign / "results.json").read_text())
passed = {r["config"] for r in previous if r["result"] == "pass"}
already = {r["config"] for r in previous if r["result"] == "pass" and r["case"] == "t_crc_reset"}
budget = json.loads((SIM / "env/resource_budget.json").read_text())
out = campaign / "reset_extension"
out.mkdir()
rows = []
for candidate in catalog:
    cfg = Config(**candidate)
    if cfg.name not in passed or cfg.name in already:
        continue
    build = campaign / cfg.name / "build"
    exe = build / "sim.exe"
    if not exe.is_file():
        exe = build / "sim"
    extension = out / cfg.name
    row = simulate(exe, "t_crc_reset", cfg, 20261025, extension, budget, paths())
    row["executable_sha256"] = digest(exe)
    rows.append(row)
    atomic_json(out / "results.json", rows)
print(f"Reset extension: {sum(row['result'] == 'pass' for row in rows)}/{len(rows)} pass")
