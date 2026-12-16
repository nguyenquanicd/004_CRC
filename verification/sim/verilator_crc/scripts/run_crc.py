"""Build and run the CRC DUT using a retained, source-bound Verilator campaign."""
import argparse
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import time

SIM = Path(__file__).resolve().parents[1]
IP = SIM.parents[2]
sys.path.insert(0, str(SIM / "models"))
from crc_model import crc, expected, qualify, serialized

CASES = ("t_crc_duplex", "t_crc_reset", "t_crc_options")
SEEDS = (20261025, 20261026, 20261027)
COVERAGE_FLAGS = ("--coverage-line", "--coverage-expr", "--coverage-toggle",
                  "--coverage-fsm", "--coverage-underscore", "--coverage-per-instance")


@dataclass(frozen=True)
class Config:
    name: str
    method: int
    data: int
    width: int = 8
    poly: int = 7
    init: int = 0
    xor: int = 0
    refin: int = 0
    refout: int = 0
    chunk: int = 8

    def arguments(self):
        fields = dict(CRC_METHOD=self.method, DATA_W=self.data, CRC_W=self.width,
                      CRC_POLY=self.poly, CRC_INIT=self.init, CRC_XOR_OUT=self.xor,
                      CRC_REF_IN=self.refin, CRC_REF_OUT=self.refout, CAL_W=self.chunk)
        return [f"-GPARA_{key}=32'h{value:08x}" for key, value in fields.items()]


def configs():
    entries = []
    for method in range(5):
        base = Config(f"M{method}", method, 1 if method == 0 else 32)
        entries.append(base)
        for refin, refout in ((0, 1), (1, 0), (1, 1)):
            entries.append(replace(base, name=f"M{method}R{refin}{refout}",
                                   refin=refin, refout=refout, init=0x5A, xor=0xA5))
        for width, poly, bus in ((2, 3, 8), (32, 0x04C11DB7, 256)):
            entries.append(Config(f"M{method}W{width}", method, 1 if method == 0 else bus,
                                  width, poly, (1 << width) - 1, (1 << (width - 1)) | 1,
                                  0, 0, width))
    entries.extend((Config("M3W6D24", 3, 24, 6, 3, 21, 42, 1, 1, 6),
                    Config("M3W3D24", 3, 24, 3, 3, 5, 2, 1, 1, 3),
                    Config("M2W16D8", 2, 8, 16, 0x1021, 0x1D0F, 0x55AA)))
    return {c.name: c for c in entries}


def atomic_json(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paths():
    suite = os.getenv("OSS_CAD_SUITE")
    if not suite and os.name == "nt" and Path("C:/Tools/oss-cad-suite/bin/verilator_bin.exe").exists():
        suite = "C:/Tools/oss-cad-suite"
    env = os.environ.copy()
    if suite:
        base = Path(suite).absolute()
        env["VERILATOR_ROOT"] = str(base / "share/verilator")
        env["PATH"] = os.pathsep.join((str(base / "bin"), str(base / "lib"), env["PATH"]))
        verilator = base / "bin" / ("verilator_bin.exe" if os.name == "nt" else "verilator")
        coverage = base / "bin" / ("verilator_coverage_bin.exe" if os.name == "nt" else "verilator_coverage")
    else:
        verilator = os.getenv("CRC_VERILATOR") or shutil.which("verilator")
        coverage = os.getenv("CRC_VERILATOR_COVERAGE") or shutil.which("verilator_coverage")
    compiler = os.getenv("CXX") or shutil.which("g++")
    if not all((verilator, coverage, compiler)):
        raise RuntimeError("Verilator, verilator_coverage and g++ must be available")
    return str(verilator), str(coverage), str(compiler), env


def invoke(args, logfile, cwd, env, timeout, allowed=(0,)):
    args = [str(a) for a in args]
    before = shutil.disk_usage(cwd).free
    started = time.monotonic()
    result = None
    with logfile.open("w", encoding="utf-8") as log:
        log.write(f"cwd: {cwd}\nargv: {json.dumps(args)}\ntimeout_s: {timeout}\n")
        log.flush()
        try:
            result = subprocess.run(args, cwd=cwd, env=env, timeout=timeout,
                                    stdout=log, stderr=subprocess.STDOUT)
        finally:
            log.write(f"\nexit: {result.returncode if result else 'timeout'}\n")
            atomic_json(logfile.with_suffix(".resource_usage.json"),
                        {"wall_seconds": time.monotonic()-started, "disk_free_before": before,
                         "disk_free_after": shutil.disk_usage(cwd).free,
                         "peak_ram_bytes": None, "peak_ram_status": "not_measured"})
    output = logfile.read_text(encoding="utf-8", errors="replace")
    if result.returncode not in allowed:
        raise RuntimeError(f"{logfile}: {output[-3000:]}")
    return result.returncode, output


def make_snapshot(campaign):
    names = [n for n in (SIM / "env/filelists/rtl.f").read_text().splitlines() if n]
    actual = [n for raw in (IP / "rtl/filelist.f").read_text().splitlines()
              if (n := raw.strip()) and not n.startswith(("#", "//"))]
    if names != actual:
        raise RuntimeError("Retained filelist and design filelist disagree")
    files = [(SIM, p) for category in ("tb", "scripts", "models", "env", "tests", "docs/00_plan")
             for p in (SIM / category).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    files += [(IP, IP / "rtl" / name) for name in ["filelist.f", *names]]
    files += [(IP, IP / "spec/CRC_Design_Specification.md")]
    if (SIM / "README.md").is_file():
        files += [(SIM, SIM / "README.md")]
    manifest = {p.relative_to(base).as_posix(): digest(p) for base, p in files}
    key = hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()[:20]
    snapshot = SIM / "snapshots" / key
    if not snapshot.exists():
        for root, original in files:
            copy = snapshot / original.relative_to(root)
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(original, copy)
        atomic_json(snapshot / "input_hashes.json", manifest)
    for name, sha256 in manifest.items():
        if digest(snapshot / name) != sha256:
            raise RuntimeError(f"Snapshot file has changed: {name}")
    atomic_json(campaign / "snapshot.json", {"path": str(snapshot), "id": key, "catalog": manifest})
    return snapshot, names


def pack_frame(bits, payload, c, rng, ignored):
    if c.method == 0:
        return [(1, 1, [b, 0, 0, 0, 0, 0, 0, 0]) for b in bits]
    lanes = c.data // 8
    beats = []
    for offset in range(0, len(payload), lanes):
        chunk = payload[offset:offset + lanes]
        valid = len(chunk)
        pad = lanes - valid
        ignored_lanes = bytes((ignored if ignored is not None else rng.randrange(256))
                              for _ in range(pad))
        word = int.from_bytes(chunk + ignored_lanes, "big")
        keep = ((1 << valid) - 1) << pad
        beats.append((keep, 8 * valid, [(word >> (i * 32)) & 0xFFFFFFFF for i in range(8)]))
    return beats


def make_vectors(path, c, seed):
    rng = random.Random(seed)
    # Payload list is shared by all methods/configurations for direct replay. Repeat
    # each prefix with ignored bytes low and high, and exercise long frames and counters.
    payloads = [b"\x00", b"\xff", b"\xa1\xb2", b"123456789"]
    for count in range(1, 33):
        payloads.extend((bytes(count), bytes([255]) * count,
                         bytes((1 << (i % 8)) for i in range(count))))
    for count in range(1, 33):
        payload = rng.randbytes(count) if hasattr(rng, "randbytes") else bytes(
            rng.randrange(256) for _ in range(count))
        payloads.extend((payload, payload))
    payloads += [bytes(rng.randrange(256) for _ in range(rng.randrange(1, 129)))
                 for _ in range(100)]
    payloads.append(bytes(range(64)))
    if c.method == 0:
        # Single-bit frames supplement, and do not replace, the common byte corpus.
        records = [(b"", [0]), (b"", [1])]
    else:
        records = []
    records.extend((payload, list(serialized(payload, c.refin))) for payload in payloads)
    lines = []
    for i, (payload, bits) in enumerate(records):
        expected_crc = (expected(payload, c) if payload else
                        crc(bits, c.width, c.poly, c.init, c.xor, c.refout))
        reference = expected_crc ^ (1 << (i % c.width)) if i % 2 else expected_crc
        beats = pack_frame(bits, payload, c, rng, 0xFF if i % 2 else 0)
        lines.append(f"{len(beats)} {expected_crc:x} {reference:x}")
        for keep, valid_bits, data in beats:
            lines.append(f"{keep:x} {valid_bits} " + " ".join(f"{word:x}" for word in data))
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def compile_runtime(campaign, tools, budget):
    _, _, compiler, env = tools
    inc = Path(env["VERILATOR_ROOT"]) / "include"
    runtime = campaign / "build_runtime"
    runtime.mkdir()
    settings = [compiler, "-std=c++20", "-O0", "-DVL_TIME_CONTEXT", "-DVM_COVERAGE=1", "-DVM_TRACE=1",
                "-DVM_TRACE_VCD=1", "-I", inc, "-I", inc / "vltstd"]
    build_env = dict(env, PATH=os.environ["PATH"], TMP=str(runtime), TEMP=str(runtime), TMPDIR=str(runtime))
    objects = []
    for suffix in ("", "_vcd_c", "_threads", "_cov"):
        name = f"verilated{suffix}"
        invoke([*settings, "-c", inc / f"{name}.cpp", "-o", f"{name}.o"],
               runtime / f"{name}.log", runtime, build_env, budget["build_timeout_seconds"])
        objects.append(runtime / f"{name}.o")
    return settings, objects


def compile_sim(c, work, snap, names, tools, budget, runtime):
    work.mkdir(parents=True)
    rtl = snap / "rtl"
    vlt, _, compiler, env = tools
    cfg = {"method": c.method, "data_width": c.data, "crc_width": c.width, "chunk": c.chunk}
    (work / "config.h").write_text("#pragma once\n" + "".join(
        f"constexpr unsigned cfg_{name} = {value}u;\n" for name, value in cfg.items()))
    vlt_cmd = [vlt, "--cc", "--assert", "--trace-vcd", "--trace-depth", "1",
               *COVERAGE_FLAGS, "--prefix", "Vcrc", "--top-module", "m_crc_engine",
               "--Mdir", work, *c.arguments(), *names]
    invoke(vlt_cmd, work / "verilate.log", rtl, env, budget["build_timeout_seconds"])
    cpp_files = sorted(work.glob("Vcrc*.cpp"))
    unity = work / "design.cpp"
    unity.write_text("".join(f'#include "{source.name}"\n' for source in cpp_files))
    exe = work / ("sim.exe" if os.name == "nt" else "sim")
    settings, objects = runtime
    build_env = dict(env, PATH=os.environ["PATH"], TMP=str(work), TEMP=str(work), TMPDIR=str(work))
    for source, output in ((snap / "tb/crc_main.cpp", "driver.o"), (unity.name, "design.o")):
        invoke([*settings, "-I", ".", "-c", source, "-o", output],
               work / f"{output}.log", work, build_env, budget["build_timeout_seconds"])
    invoke([compiler, "driver.o", "design.o", *objects, "-pthread", "-o", exe.name],
           work / "link.log", work, build_env, budget["build_timeout_seconds"])
    return exe


def simulate(exe, case, config, seed, folder, budget, tools, trace=False, fault="-"):
    folder.mkdir(parents=True)
    vector = folder / "vectors.txt"
    make_vectors(vector, config, seed)
    coverage = folder / "coverage.dat"
    wave = folder / "trace.vcd" if trace else "-"
    args = [exe, vector, seed, wave, coverage, case, fault]
    code, log = invoke(args, folder / "simulation.log", SIM, dict(tools[3], PATH=os.environ["PATH"]),
                       budget["simulation_timeout_seconds"], allowed=(0, 1, 2))
    passed = code == 0 and bool(re.search(r"^PASS checks=[1-9]\d* cycles=[1-9]\d*$", log, re.M))
    passed = passed and coverage.is_file() and (not trace or wave.is_file())
    failure = next((line for line in log.splitlines() if line.startswith("FAIL ")), "")
    row = {"config": config.name, "method": config.method, "case": case, "seed": seed,
           "fault": fault, "result": "pass" if passed else "fail", "first_failure": failure,
           "bins": re.findall(r"^BIN (\S+)$", log, re.M),
           "coverage": str(coverage) if coverage.is_file() else None,
           "waveform": str(wave) if trace and wave.is_file() else None,
           "log": str(folder / "simulation.log"),
           "hashes": {p.name: digest(p) for p in folder.iterdir() if p.is_file()}}
    atomic_json(folder / "result.json", row)
    print(f'{config.name} {case} seed={seed} fault={fault}: {row["result"]} {failure}', flush=True)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", nargs="+", choices=configs())
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--tier", choices=("smoke", "nightly", "full"), default="smoke")
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    available = configs()
    selection = args.config or {
        "smoke": ["M2"], "nightly": [f"M{i}" for i in range(5)],
        "full": list(available),
    }[args.tier]
    seeds = (args.seed,) if args.seed is not None else SEEDS if args.tier != "smoke" else SEEDS[:1]
    campaign = SIM / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    campaign.mkdir(parents=True)
    print(f"Campaign {campaign}", flush=True)
    budget = json.loads((SIM / "env/resource_budget.json").read_text())
    tools = paths()
    snap, names = make_snapshot(campaign)
    atomic_json(campaign / "model_qualification.json", {"known_answers_passed": qualify()})
    atomic_json(campaign / "configs.json", [asdict(available[name]) for name in selection])
    env = tools[3]
    atomic_json(campaign / "environment.json", {"VERILATOR_ROOT": env.get("VERILATOR_ROOT"),
                "compiler": str(tools[2]), "python_version": sys.version})
    for tool, label in zip(tools[:3], ("verilator", "verilator_coverage", "compiler")):
        invoke([tool, "--version"], campaign / f"{label}.log", SIM, env, 10)
    if not env.get("VERILATOR_ROOT"):
        env["VERILATOR_ROOT"] = subprocess.check_output(
            [tools[0], "--getenv", "VERILATOR_ROOT"], text=True, env=env).strip()
    runtime = compile_runtime(campaign, tools, budget)
    rows = []
    for name in selection:
        free = shutil.disk_usage(campaign).free
        if free < budget["disk_free_floor_bytes"] + budget["pilot_output_budget_bytes"]:
            raise RuntimeError(f"Disk budget stop: {free} available bytes")
        c = available[name]
        try:
            exe = compile_sim(c, campaign / name / "build", snap, names, tools, budget, runtime)
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            rows.append({"config": name, "method": c.method, "result": "build_fail", "error": str(error)})
            atomic_json(campaign / "results.json", rows)
            print(f"{name}: build fail {error}", flush=True)
            continue
        cases = (args.case,) if args.case else (
            ("t_crc_duplex",) if name == f"M{c.method}" else
            ("t_crc_options", "t_crc_reset") if name == f"M{c.method}R11" else
            ("t_crc_options",))
        for case in cases:
            for seed in seeds:
                record_wave = args.trace and seed == seeds[0]
                rows.append(simulate(exe, case, c, seed, campaign / name / case / str(seed),
                                     budget, tools, trace=record_wave))
                atomic_json(campaign / "results.json", rows)
        if not args.case and name == "M2":
            for fault, check in (("crc", "chk_crc"), ("compare", "chk_compare"),
                                 ("stall", "a_result_holds"), ("missing", "chk_latency")):
                fault_row = simulate(exe, "t_crc_duplex", c, seeds[0],
                                     campaign / name / "qualification" / fault, budget, tools, fault=fault)
                fault_row["result"] = "killed" if fault_row["first_failure"].startswith(f"FAIL {check} ") else "survived"
                rows.append(fault_row)
                atomic_json(campaign / "results.json", rows)
    successful = {"pass", "killed"}
    print(f"Campaign result: {sum(r['result'] in successful for r in rows)}/{len(rows)} accepted", flush=True)
    return int(not rows or any(r["result"] not in successful for r in rows))


if __name__ == "__main__":
    sys.exit(main())
