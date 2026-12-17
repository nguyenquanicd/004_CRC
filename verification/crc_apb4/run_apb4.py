"""Build and run the APB4 CRC integration with native Verilator and G++.

Usage: python verification/crc_apb4/run_apb4.py [--depth 2 16 1024] [--cdc-matrix]
Inputs: active APB4 filelist, independent CRC oracle and retained C++ testbench.
Outputs: per-run logs, independent vectors and a JSON verdict under runs/.
Exit codes: 0 for all expected results; any build, lint or test failure returns nonzero.
"""
import argparse
import binascii
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
IP = HERE.parents[1]
LEGACY = IP / "verification/sim/verilator_crc"
sys.path.extend(str(LEGACY / folder) for folder in ("scripts", "models"))
from crc_model import crc, serialized
from run_crc import atomic_json, digest, invoke, paths

TESTS = ("apb4_register_contract", "apb4_crc_profiles", "apb4_dma_long", "apb4_cdc_irq_reset")
FILELIST = IP / "rtl/filelist_apb4.f"


def make_vectors(target):
    corpus = [
        (2, 3, 1, 1, 0, 0, b"\x71"),
        (3, 5, 2, 3, 1, 0, b"\x12\xab"),
        (7, 9, 0x36, 0x70, 1, 1, b"\x12\x34\x80"),
        (8, 7, 0, 0, 0, 0, b"123456789"),
        (16, 0x1021, 0x1234, 0x5555, 0, 1, bytes(range(17))),
        (23, 0x701135, 0x4561, 0x554233, 1, 0, bytes(range(30))),
        (31, 0x04C11DB7, 0x07239564, 0x7534, 0, 0, bytes(range(47))),
        (32, 0x04C11DB7, 0x88765A23, 0x334AAFFF, 0, 1, bytes(range(100))),
    ]
    # Sweep every legal width with varied input/output reflections and lengths.
    for width in range(2, 33):
        mask = (1 << width) - 1
        poly = (0x9E3779B9 & mask) | 1
        payload = bytes((i * 73 + width * 11) & 255 for i in range(1 + width % 19))
        corpus.append((width, poly, 0x87AC3219 & mask, 0x553298FA & mask,
                       width & 1, (width >> 1) & 1, payload))
    vectors = []
    for width, poly, init, xor, refin, refout, data in corpus:
        answer = crc(serialized(data, refin), width, poly, init, xor, refout)
        vectors.append(f"{width} {refin} {refout} {poly:x} {init:x} {xor:x} {answer:x} {data.hex()}")
    # Convert the conventional CRC-32 initial state to the augmented recurrence's
    # preimage. The model qualification also checks the standard check string.
    data = bytes(((i * 37) ^ (i >> 5) ^ 0xA9) & 255 for i in range(65539))
    answer = binascii.crc32(data)
    vectors.append(f"32 1 1 04c11db7 46af6449 ffffffff {answer:x} {data.hex()}")
    target.write_text("\n".join(vectors) + "\n", encoding="ascii")


def compile_runtime(campaign, compiler, env, inc):
    build = campaign / "runtime"
    build.mkdir()
    env = dict(env, TMP=str(build), TEMP=str(build), TMPDIR=str(build))
    settings = [compiler, "-std=c++20", "-O0", "-DVL_TIME_CONTEXT",
                "-I", inc, "-I", inc / "vltstd"]
    objects = []
    for name in ("verilated", "verilated_threads", "verilated_timing"):
        invoke([*settings, "-c", inc / f"{name}.cpp", "-o", f"{name}.o"],
               build / f"{name}.log", build, env, 180)
        objects.append(build / f"{name}.o")
    return settings, objects


def compile_apb(campaign, depth, branch, verilator, env, native_env, runtime):
    work = campaign / f"depth{depth}_{branch}"
    work.mkdir()
    defines = ["+define+VLSIT_SYNTHESIS"] if branch == "synthesis" else []
    invoke([verilator, "--cc", "--timing", "--assert", "--public-flat-rw", "--top-module", "m_crc_apb4",
            "--prefix", "Vcrc_apb4", "--Mdir", work, f"-GPARA_FIFO_DEPTH=32'd{depth}", *defines,
            "-F", FILELIST], work / "verilate.log", IP, env, 180)
    settings, runtime_objects = runtime
    script = work / "design.cpp"
    script.write_text("".join(f'#include "{p.name}"\n' for p in sorted(work.glob("Vcrc_apb4*.cpp"))))
    env = dict(native_env, TMP=str(work), TEMP=str(work), TMPDIR=str(work))
    for source, obj in ((HERE / "tb_crc_apb4.cpp", "test.o"), (script.name, "design.o")):
        invoke([*settings, "-I", ".", "-c", source, "-o", obj],
               work / f"{obj}.log", work, env, 180)
    name = "sim.exe" if os.name == "nt" else "sim"
    invoke([settings[0], "test.o", "design.o", *runtime_objects, "-pthread", "-o", name],
           work / "link.log", work, env, 180)
    return work / name


def lint_and_baseline(campaign, verilator, env):
    baseline = IP / "review/crc_apb4/baseline_rtl"
    rtl = IP / "rtl"
    originals = sorted(p.name for p in baseline.glob("*.sv"))
    current = [name for line in (rtl / "filelist.f").read_text().splitlines()
               if (name := line.strip()) and not name.startswith(("#", "//"))]
    for method in range(5):
        params = [f"-GPARA_CRC_METHOD=32'd{method}",
                  f"-GPARA_DATA_W=32'd{1 if method == 0 else 32}"]
        reports = []
        for name, tree, sources in (("baseline", baseline, originals), ("modified", rtl, current)):
            _, log = invoke([verilator, "--lint-only", "--top-module", "m_crc_engine",
                             *params, *sources], campaign / f"lint_{name}_m{method}.log",
                            tree, env, 60)
            reports.append([line for line in log.splitlines() if re.match(r"^%(Warning|Error)", line)])
        if set(reports[1]) - set(reports[0]):
            raise RuntimeError(f"Legacy lint introduced diagnostics for method {method}")
    invoke([verilator, "--lint-only", "--top-module", "m_crc_apb4", "-F", FILELIST],
           campaign / "lint_apb4.log", IP, env, 60)
    for depth in (1, 3, 2048):
        code, log = invoke([verilator, "--lint-only", "--top-module", "m_crc_apb4",
                            f"-GPARA_FIFO_DEPTH=32'd{depth}", "-F", FILELIST],
                           campaign / f"reject_depth{depth}.log", IP, env, 60, allowed=(0, 1))
        if not code or "m_crc_invalid_config" not in log:
            raise RuntimeError(f"Invalid FIFO depth {depth} did not fail with its expected guard")
    code, log = invoke([verilator, "--lint-only", "--top-module", "m_crc_apb4", *originals],
                       campaign / "baseline_apb_unavailable.log", baseline, env, 60, allowed=(0, 1))
    if not code or not re.search(r"(?i)specified top (?:module|level).*m_crc_apb4|"
                                 r"m_crc_apb4.*not found", log):
        raise RuntimeError("Baseline negative check did not establish missing APB top")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--depth", type=int, nargs="+", choices=(2, 16, 1024), default=(2, 16, 1024))
    parser.add_argument("--cdc-matrix", action="store_true",
                        help="run the synthesis cell view and three distinct metastability seeds")
    args = parser.parse_args()
    campaign = HERE / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    campaign.mkdir(parents=True)
    print(f"APB4 campaign {campaign}", flush=True)
    verilator, _, compiler, env = paths()
    root = env.get("VERILATOR_ROOT")
    if not root:
        import subprocess
        root = subprocess.check_output([verilator, "--getenv", "VERILATOR_ROOT"], env=env, text=True).strip()
    native_env = dict(env, PATH=os.environ["PATH"])
    inc = Path(root) / "include"
    invoke([verilator, "--version"], campaign / "verilator.log", IP, env, 10)
    invoke([compiler, "--version"], campaign / "compiler.log", IP, native_env, 10)
    vectors = campaign / "vectors.txt"
    make_vectors(vectors)
    inputs = [*sorted((IP / "rtl").glob("*.sv")), FILELIST, HERE / "tb_crc_apb4.cpp",
              HERE / "run_apb4.py", vectors, LEGACY / "models/crc_model.py"]
    for folder in ("000_Common/rtl_lib", "000_Common/rtl_cells", "001_AsyncGrayFIFO/rtl",
                   "010_Async4PhaseHandshake/rtl"):
        inputs.extend(sorted((IP.parent / folder).glob("*.sv")))
        inputs.extend(sorted((IP.parent / folder).glob("*.f")))
    atomic_json(campaign / "inputs.json", {str(p): digest(p) for p in inputs})
    lint_and_baseline(campaign, verilator, env)
    runtime = compile_runtime(campaign, compiler, native_env, inc)
    results = []
    branches = {"metastable": (1, 19, 97), "synthesis": (None,)} if args.cdc_matrix else {
        "metastable": (1,)}
    for depth in args.depth:
        for branch, seeds in branches.items():
            exe = compile_apb(campaign, depth, branch, verilator, env, native_env, runtime)
            for bus, core, phase in ((2, 11, 3), (7, 2, 1)):
                for seed in seeds:
                    tag = f"{branch}_seed{seed}" if seed is not None else branch
                    name = f"depth{depth}_bus{bus}_core{core}_{tag}"
                    log_path = campaign / f"{name}.log"
                    seed_args = [f"+AFIFO_MSYNC_SEED={seed}", f"+RSTSYNC_MSYNC_SEED={seed}"] if (
                        seed is not None) else []
                    label = f"SIM-BRANCH: {branch}" + (f" seed={seed}" if seed is not None else "")
                    _, log = invoke([exe, vectors, depth, bus, core, phase, *seed_args],
                                    log_path, HERE, native_env, 240)
                    with log_path.open("a", encoding="utf-8") as handle:
                        handle.write(label + "\n")
                    passed = re.findall(r"^TB_RESULT: PASS (\w+)", log, re.M)
                    if set(passed) != set(TESTS):
                        raise RuntimeError(f"Missing testcase results for {name}")
                    result = {"depth": depth, "bus_half": bus, "core_half": core, "phase": phase,
                              "branch": branch, "seed": seed, "tests": passed, "log": log_path.name}
                    results.append(result)
                    atomic_json(campaign / "results.json", results)
                    print(f"{name}: {len(passed)}/{len(TESTS)} pass", flush=True)
    print(f"APB4 results: {len(results) * len(TESTS)}/{len(results) * len(TESTS)} pass")


if __name__ == "__main__":
    main()
