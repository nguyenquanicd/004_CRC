# 004_CRC

[1. Overview and features](#1-overview-and-features) · [2. Block diagram](#2-block-diagram) · [3. Verification status](#3-verification-status) · [4. RTL and simulation](#4-rtl-and-simulation) · [5. Tổng quan](#5-tổng-quan)

## 1. Overview and features

The CRC engine generates and checks cyclic redundancy check (CRC) values over streamed frames. It has a generator channel and a checker channel. They run independently and concurrently in one clock and reset domain. One parameter selects the CRC implementation at elaboration. Every implementation gives the same CRC and check result for the same frame and CRC parameters.

**[Configurable CRC Engine Design Specification](spec/CRC_Design_Specification.md)**

- Generic CRC parameters: width from 2 to 32 bits, polynomial, initial value, final XOR mask, and input and output bit reflection. The default is an 8-bit CRC with polynomial `0x07` on 32-bit data.
- Five implementations selected by `PARA_CRC_METHOD`. Each channel instantiates only the selected one.

  | Method | Module | Processing |
  |---:|---|---|
  | 0 | `m_crc_serial` | One input bit per cycle on a 1-bit stream |
  | 1 | `m_crc_initial_value` | Each captured word is processed one bit per cycle |
  | 2 | `m_crc_parallel` | One full-word recurrence per cycle (default) |
  | 3 | `m_crc_parallel_crcw` | One `PARA_CAL_W`-bit chunk per cycle |
  | 4 | `m_crc_parallel_full` | One full-word recurrence per cycle, for frames that use reflection and final XOR |

- Valid/ready frame streams with per-byte keep and a last-beat marker. The checker samples the reference CRC with the accepted final beat and returns a pass or fail result.
- Each channel holds its result until it is accepted, which stalls only that channel. A synchronous active-low reset clears frames in progress and pending results.
- Illegal parameter combinations stop elaboration.

## 2. Block diagram

![CRC engine block diagram showing the structural top with independent generator and checker channels, each containing one selected CRC method instance](spec/figures/vlsit_block_diagram.svg)

[Editable draw.io diagram](spec/figures/vlsit_block_diagram.drawio) · [Architecture in the design specification](spec/CRC_Design_Specification.md#52-block-diagram)

## 3. Verification status

- **Verilator regression.** 140/140 simulations passed across 33 configurations and methods 0–4, and all 739 functional coverage bins were hit. Source-point line, branch and expression coverage reached 100%. Four injected faults were all detected. [Verification report](verification/sim/verilator_crc/docs/verification_report.md)
- **RTL rule fixes.** BUG-001–003 are fixed and awaiting engineer confirmation: the remainder operators, the `reg_crc_valid` write priority, and the logic in the `m_crc_check` wrapper. After the fixes, the main campaign passed 118/118 (114 tests and 4 injected faults detected). All five methods elaborated and passed lint, and 21/21 illegal parameter sets were rejected. [Bug report](verification/sim/verilator_crc/docs/bug_report.md)
- **Timing.** The specification sets no frequency or area target. Timing closure needs the SoC library, constraints and STA.

## 4. RTL and simulation

The top module is `m_crc_engine`. Use [`rtl/filelist.f`](rtl/filelist.f) for the design sources.

With Verilator and a C++20 compiler on `PATH`, run a full regression and a targeted reset test from `verification/sim/verilator_crc/`. Each run writes a new campaign under `runs/`. On Windows, put the `bin` directory of the C++ compiler first on `PATH` so the simulator loads the matching C++ runtime.

```text
python scripts/run_crc.py --tier full
python scripts/run_crc.py --config M1R11 --case t_crc_reset --seed 20261025 --trace
```

| Path | Contents |
|---|---|
| [`spec/`](spec/README.md) | Design specification, diagrams, and waveforms |
| [`rtl/`](rtl/filelist.f) | Synthesizable RTL and design filelist |
| [`verification/`](verification/docs/verificationREADME.md) | Icarus Verilog sanity tests and supporting artifacts |
| [`verification/sim/verilator_crc/`](verification/sim/verilator_crc/README.md) | Verilator testbench, Python reference model, testcase vectors, and verification reports |

## 5. Tổng quan

CRC engine tạo và kiểm tra CRC cho các frame dạng stream. Kênh tạo CRC và kênh kiểm tra CRC hoạt động độc lập, đồng thời, trong cùng một miền clock và reset. Tham số `PARA_CRC_METHOD` chọn một trong năm cách triển khai khi elaboration: serial bit, serial word, song song toàn từ, theo chunk, hoặc song song có reflection và XOR cuối. Mọi cách triển khai cho cùng kết quả CRC với cùng frame và tham số. Độ rộng CRC từ 2 đến 32 bit, đa thức, giá trị khởi tạo, XOR cuối và reflection đều cấu hình được. Bộ kiểm tra lấy CRC tham chiếu cùng beat cuối và trả kết quả đạt hoặc không đạt.

[Đặc tả thiết kế](spec/CRC_Design_Specification.md) · [Báo cáo lỗi và bản sửa RTL](verification/sim/verilator_crc/docs/bug_report.md) · [Báo cáo xác minh Verilator](verification/sim/verilator_crc/docs/verification_report.md)
