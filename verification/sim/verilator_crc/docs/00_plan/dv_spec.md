# 004_CRC Design Verification Specification

| Item | Value |
|---|---|
| Document | dv_spec.md |
| Version | 0.2 |
| Issue | as-built |
| Date | 2026-12-16 |
| Status | Draft for engineering review. No part of this document is a sign-off. |
| Author | Codex, GPT-6. AI-generated design draft. |
| Companion documents | vplan.csv, requirements.txt, signoff.md |
| Diagram source | figures/crc_cpp_environment.drawio, figures/crc_cpp_structure.drawio, figures/crc_sv_environment.drawio |

**How to read this document.** Các tham chiếu `path:line` tính từ gốc IP và được đối chiếu ngày 2026-12-16. Mục 1–3 ghi phạm vi, phương pháp và hai phương án. Mục 4–8 đối chiếu kiến trúc G1 và triển khai C++. Mục 9–14 ghi testcase, trạng thái đo và quyết định. Các phần mô tả phương án G1 có chú thích về luồng đang chạy. Thiết kế RTL được giữ nguyên.

## 1. Introduction

### 1.1 Mục đích

Xác minh block Cyclic Redundancy Check (CRC) bằng Verilator, với code coverage 100% cho từng metric có điểm đo và 100% bin chức năng đã duyệt. Xem `verification/sim/verilator_crc/docs/00_plan/signoff.md:11` và `spec/CRC_Design_Specification.md:432`.

### 1.2 Phạm vi

Bao gồm top `m_crc_engine` với method 0–4, generator/checker, reset, mask, tham số, so CRC, latency và stall (`spec/CRC_Design_Specification.md:120`, `spec/CRC_Design_Specification.md:299`). Filelist dự kiến `rtl/filelist.f` theo `Makefile:19`. Kiểm tra nguồn compile và hash filelist sau khi chốt test.

Out of scope

- Gate-level timing, công suất và phân tích diện tích thuộc SoC và cần thư viện/corner (`spec/CRC_Design_Specification.md:373`).
- Giả lập metastability do IP chỉ định một clock đồng bộ (`spec/CRC_Design_Specification.md:246`).
- X-propagation bốn trạng thái và proof toàn miền trạng thái. Mức kiểm tra invariant ở bản này là simulation assertion theo `spec/CRC_Design_Specification.md:457`.
- Kiểm tra tương thích profile CRC bên ngoài và đáp ứng lỗi runtime của mask ngoài hợp đồng (`spec/CRC_Design_Specification.md:114`, `spec/CRC_Design_Specification.md:368`).

### 1.3 Tham chiếu

| Key | Document |
|---|---|
| HDS | `spec/CRC_Design_Specification.md:3`, VLSIT-CRC-SPEC 0.1, baseline được chấp nhận tại G0 |
| PLAN | `verification/sim/verilator_crc/docs/00_plan/vplan.csv:1` |
| LANG | IEEE 1800-2017 theo `spec/CRC_Design_Specification.md:97` |

### 1.4 Viết tắt

| Term | Meaning |
|---|---|
| DUT | Design under test |
| BFM | Bus functional model |
| RTL | Register-transfer level |
| FSM | Finite-state machine |

### 1.5 Biên DUT

| Item | Value | Source |
|---|---|---|
| Top và tham số | `m_crc_engine`, chín tham số elaboration, method 0–4 | `spec/CRC_Design_Specification.md:268` |
| Thành phần bên trong | Hai wrapper `m_crc_gen`, `m_crc_check`, mỗi wrapper có một leaf theo method | `spec/CRC_Design_Specification.md:396` |
| Thành phần mô phỏng | Producer và consumer cho từng stream, clock/reset và model CRC | `spec/CRC_Design_Specification.md:179` |
| Clock/reset | `i_clk_crc` cạnh lên, `i_rst_n_crc` đồng bộ mức thấp | `spec/CRC_Design_Specification.md:246`, `spec/CRC_Design_Specification.md:258` |

### 1.6 Tài liệu trước đây

| Earlier document | Nội dung | Replaced by section |
|---|---|---|
| `verification/docs/tests__sanityverification_report.md` | Báo cáo sanity legacy | Mục 9–12 cho campaign này |
| `verification/docs/legacy_planREADME.md` | Chỉ dẫn truy vết testcase | Mục 2.6 |
| `verification/docs/simREADME.md`, `verification/docs/modelsREADME.md`, `verification/docs/testsREADME.md`, `verification/docs/verificationREADME.md` | Chỉ dẫn vị trí và replay cũ | Mục 4–8, Appendix A cho campaign này |

## 2. Verification strategy

### 2.1 Mục tiêu

1. Scoreboard so CRC từng frame với mô hình Python và đối chiếu chéo cùng frame trên các methods (`spec/CRC_Design_Specification.md:120`).
2. Monitor và checker phán định counter, latency, reset, stall, kết quả match/mismatch và độc lập giữa hai kênh (`spec/CRC_Design_Specification.md:122`, `spec/CRC_Design_Specification.md:342`).
3. Kiểm tra elaboration phán định hierarchy đúng và lỗi tham số; tool báo các điểm code coverage chưa hit (`spec/CRC_Design_Specification.md:128`, `spec/CRC_Design_Specification.md:438`).

### 2.2 Cấp độ

| Level | Scope | Location | Tool | Oracle |
|---|---|---|---|---|
| Model | Phép chia đa thức và bit order | models | Python | Known-answer và kiểm tra bằng tay trên CRC nhỏ |
| Qualification | Đối chứng monitor/scoreboard/driver | tests | C++, Python | Event trace đúng, corrupted CRC, duplicate và drop |
| Block | `m_crc_engine` theo từng method | tb, env | Verilator | Vector, quan sát cổng và assertion |
| Static | Hierarchy, lỗi tham số, lint | scripts | Verilator và VLSIT rule checker | Đối chiếu danh sách leaf, thông báo chẩn đoán và mã thoát |

### 2.3 Nguyên tắc

Lấy giá trị kỳ vọng từ hợp đồng ở `spec/CRC_Design_Specification.md:284` và `spec/CRC_Design_Specification.md:352`. Máy quyết định verdict từ các checkpoint. Giữ hash baseline, lệnh, seed, stdout/stderr, waveform, coverage thô và đối chứng fail-before/pass-after. Budget lấy từ `verification_plan.md` mục 5–6, cập nhật phép đo ở pilot và chạy một job mỗi lần.

### 2.4 Phương pháp theo chức năng

| Feature group | Model/unit | Block / static | Oracle | Checks | Status |
|---|---|---|---|---|---|
| CRC và compare | Known-answer | duplex, options | Đa thức GF(2) | CRC / match / latency | Planned |
| Framing, stall, lane | Event trace | duplex, options | Accepted handshake | Đếm, giữ ổn định, so lane | Planned |
| Reset và độc lập | Event trace | reset, duplex | Counter + lịch bao | Reset edge, hủy, tiến triển | Planned |
| Tham số và quy tắc | N/A | static | Elaboration, lint tĩnh | Hierarchy, negative matrix | Planned |

### 2.5 Mục tiêu chi phối kiến trúc

| Goal | Value | Source |
|---|---|---|
| Giao diện | Hai stream độc lập dùng chung clock/reset | `spec/CRC_Design_Specification.md:192` |
| Model | Python, offline vector and expected results | `spec/CRC_Design_Specification.md:291` |
| Tái sử dụng dọc | Đề xuất giữ monitor thụ động dùng được trong harness host. Kế hoạch SoC unknown. | `spec/CRC_Design_Specification.md:56` |
| Tái sử dụng ngang | Đề xuất dùng lại encoder vector và model polynomial cho IP có cùng quy ước | `spec/CRC_Design_Specification.md:288` |
| Cấu hình và quy mô | Method 0–4, danh sách testcase trong vplan | `spec/CRC_Design_Specification.md:137`, `verification_plan.md` mục 6 |
| Công cụ | Có Verilator 5.053, Python 3.12, G++ 16.2. Không yêu cầu VIP hoặc UVM. | Phiên kiểm tra công cụ ngày 2026-12-16 được ghi trong `verification_plan.md` mục 5 |
| Lịch và kinh nghiệm nhóm | Unknown. Cả hai phương án dùng công cụ đang có. | Chưa có yêu cầu lịch hoặc ngôn ngữ từ người duyệt |

### 2.6 Truy vết

```powershell
python $env:VLSIT_DV_PLAN_TOOL export docs/00_plan/vplan.csv
```

Bảng tổng hợp từ bản export của vplan, gộp theo requirement ID. Run evidence được liên kết trong vplan.

| Requirement | Testcases | Checks | Coverage bins | Latest result |
|---|---|---|---|---|
| REQ-FUNC-001 | t_crc_duplex, t_crc_options | chk_cross_method | cg_five_methods, cg_option_equivalence | passing, 20261216T134711.461187Z |
| REQ-FUNC-002 | t_crc_duplex, t_crc_options, t_crc_reset | chk_crc, chk_latency | cg_crc_and_latency, cg_option_matrix, cg_post_reset_init | passing, 20261216T134711.461187Z |
| REQ-FUNC-003 | t_crc_duplex, t_crc_options | chk_compare | cg_match_mismatch_capture, cg_option_compare | passing, 20261216T134711.461187Z |
| REQ-IF-001 | t_crc_duplex, t_crc_options, t_crc_reset | chk_framing, a_no_early_or_duplicate | cg_frame_length_and_balance, cg_option_frame_balance, cg_abort_and_fresh_frame | passing, 20261216T134711.461187Z |
| REQ-IF-002 | t_crc_duplex | chk_input_stall, a_input_holds | cg_stalled_final | passing, 20261216T134711.461187Z |
| REQ-IF-003 | t_crc_duplex, t_crc_reset | chk_result_hold, a_result_holds, a_pending_blocks | cg_result_wait_and_release, cg_reset_clears_pending | passing, 20261216T134711.461187Z |
| REQ-IF-004 | t_crc_duplex, t_crc_options | chk_lane_order | cg_legal_prefixes, cg_reflected_prefixes | passing, 20261216T134711.461187Z |
| REQ-IF-005 | t_crc_duplex, t_crc_reset | chk_independent, a_peer_progress | cg_progress_both_directions, cg_reset_mixed_phases | passing, 20261216T134711.461187Z |
| REQ-RESET-001 | t_crc_reset | chk_reset, a_sampled_reset | cg_idle_active_pending_reset | passing, 20261216T134711.461187Z |
| REQ-PARAM-001 | t_crc_static | chk_hierarchy | cg_selector_hierarchy | passing, 20261216T134711.461187Z |
| REQ-PARAM-002 | t_crc_static | chk_param_guard | cg_parameter_classes | passing, 20261216T134711.461187Z |
| REQ-RTL-001 | t_crc_static | chk_rtl_rules | cg_lint_and_rules | failing, 20261216T134711.461187Z |

Mọi requirement trong inventory có test, check và bin được lập kế hoạch.

## 3. Environment options and the user's choice

### 3.1 Phương án

#### Option C++ harness và Python vectors

[Kiến trúc C++](figures/crc_cpp_environment.drawio). Một runner Python tạo vector và build riêng từng cấu hình. C++ điều khiển clock và các stream qua cổng public được Verilator sinh, monitor đọc event, checker SystemVerilog gắn ngoài DUT. Mỗi test khai báo cấu hình và gọi một tổ hợp scenario, ví dụ `duplex_hold_both_directions`. Dùng lại compiler/toolchain đang có và hướng tích hợp `--cc` từ `verification/tests/run_flow.py`. Harness được file đó tham chiếu hiện không có trong checkout, nên mã mới sẽ được soạn từ đặc tả sau G1.

#### Option SystemVerilog BFM và Python vectors

[Kiến trúc SystemVerilog](figures/crc_sv_environment.drawio). Test module top dùng clock/reset, task BFM và assertion SystemVerilog, đọc cùng loại vector Python. Mỗi test khai báo scenario list, ví dụ task `run_duplex`, với monitor và scoreboard thụ động ở module dùng chung. Tái sử dụng danh mục vector và quy tắc kiểm tra từ plan.

### 3.2 So sánh

| Criterion | C++ harness | SystemVerilog BFM |
|---|---|---|
| Reuse across tests | Runner, driver và scoreboard chung | Test module dùng chung task BFM và checker |
| Vertical reuse | Event struct cho harness host C++ | Wrapper và monitor SystemVerilog cho bench cấp cao |
| Horizontal reuse | Decoder event và model Python dựa trên profile | BFM tham số hóa giao diện và model Python |
| Effort per testcase | Một khai báo config và danh sách scenario; thời gian unknown | Một cấu hình hoặc module test rất ngắn; thời gian unknown |
| Environment build effort | Chốt compile/link driver host và trace adapter; thời gian unknown | Chốt timing runtime, task driver và vector decoder; thời gian unknown |
| Simulation speed | Đo pilot theo số cycle/s | Đo pilot cùng workload |
| Random and coverage | Seed Python và raw Verilator coverage | Seed Python và raw Verilator coverage |
| Reference model | File vector có frame ID | Cùng file vector, đọc từ test module |
| Debug | Port waveform, cycle counter và C++ event log | Port waveform, SVA và log ngay trong testbench |
| Tools and licenses | Python, Verilator và G++, không thêm license | Python, Verilator và compiler C++, không thêm license |
| Learning curve | C++ host adapter và scheduling hai pha | SystemVerilog scheduling và Verilator timing |
| Main risk | Nhầm thời điểm lấy mẫu handshake trước/sau cạnh lên | Race giữa driver và process lấy mẫu trong testbench |
| Fit for this DUT | Gần flow `--cc` sẵn, thuận tiện replay từ Python trên Windows | Thuận tiện nếu cần tái dùng BFM/monitor ở bench SystemVerilog khác |

### 3.3 Khuyến nghị

Chọn **C++ harness** vì hai kênh dùng một clock, Verilator có thể expose đủ các cổng cần quan sát, và flow cũ đã có ví dụ gọi native Verilator và compiler trực tiếp trên Windows.

### 3.4 Quyết định người dùng

| Decision | Value |
|---|---|
| Chosen option | C++ + Python |
| User's reason or own idea (verbatim) | Chọn vì dễ replay cùng vector và seed trên cả 5 phương pháp. |
| Date and person | Nguyễn Quân, 2026-12-16 |

## 4. Environment architecture

### 4.1 Block diagrams

![Figure 1 - Environment](figures/crc_cpp_environment.svg)

*Figure 1 - Environment.* Luồng vector, hai stream, kiểm tra cổng và dữ liệu coverage. [Nguồn draw.io](figures/crc_cpp_environment.drawio)

![Figure 2 - Testbench structure](figures/crc_cpp_structure.svg)

*Figure 2 - Testbench structure.* Clock/reset, wrapper, DUT, checker và host test. [Nguồn draw.io](figures/crc_cpp_structure.drawio)

Legend trong mỗi figure phân biệt active màu xanh dương, passive màu tím, DUT màu xanh lá, luồng offline màu xám. Các hình giữ kiến trúc G1, có trong snapshot 6528d592916a8d4a9fb0. Trong triển khai, CrcDriver truy cập model Vcrc của m_crc_engine trực tiếp. Hàm sample và CrcChecks thay cho wrapper, monitor tách file và SV bind trong hình. Cùng một observer C++ thực hiện kiểm tra handshake và đối chứng lỗi tại biên DUT.

### 4.2 Lớp

| Layer | Contents | Changes for new test |
|---|---|---|
| Test | File cấu hình và scenario list | Có |
| Scenario | Hàm chọn frame, stall và reset schedule | Khi phát sinh tổ hợp cần tái dùng |
| Environment | Vectors, driver, monitor, scoreboard, assertion và coverage | Khi hợp đồng thay đổi |
| Interface | Wrapper clock/reset và mapping cổng | Khi biên DUT thay đổi |

### 4.3 File map

| File | Lines | Role |
|---|---|---|
| `scripts/run_crc.py` | Not implemented | run_crc.py — Chọn cấu hình, build, kiểm tra mã thoát và lưu receipt cùng hash đầu vào. |
| `models/crc_model.py` | Not implemented | crc_model.py — Tính phần dư đa thức độc lập và xuất vector cùng kết quả dự kiến. |
| `tb/crc_main.cpp` | Not implemented | CrcDriver — Điều khiển clock/reset và giữ hai stream đầu vào tới khi được nhận. |
| `tb/crc_sim_top.sv` | Not implemented | crc_sim_top — Truyền tham số và cổng tới DUT, kết nối checker tại biên. |
| `env/crc_monitor.cpp` | Not implemented | CrcMonitor — Lấy mẫu cổng thụ động trước/sau cạnh lên và tạo event theo chu kỳ. |
| `env/crc_checks.cpp` | Not implemented | CrcChecks — So CRC, quyết định, latency và thứ tự. Đếm nghĩa vụ và thu bin chức năng từ event quan sát. |
| `env/assertions/crc_port_assert.sv` | Not implemented | crc_port_assert — Kiểm tra ổn định và trạng thái pending trên các cổng public của hai kênh. |
| `scripts/crc_coverage.py` | Not implemented | crc_coverage.py — Phân tích điểm coverage gốc và đối chiếu ID đã được kích hoạt với catalog. |
| `env/filelists/rtl.f` | Not implemented | Filelist retained, bám nguồn release sau bước đối chiếu |

File thực chạy gồm `scripts/run_crc.py:116` (runner, snapshot), `models/crc_model.py:14` (mô hình), `tb/crc_main.cpp:100` (checker) và `tb/crc_main.cpp:205` (driver/monitor). Filelist đã đối chiếu trước build. Script static, gộp coverage, reset extension và audit nằm trong `scripts/`. Các tên file tương lai trong bảng là tham chiếu phương án G1, trước tích hợp.

### 4.4 Cấu hình

| Knob | Type and range | Default | Effect |
|---|---|---|---|
| `PARA_CRC_METHOD`, `PARA_CRC_W`, `PARA_DATA_W`, `PARA_CAL_W` | Integer, range và quan hệ theo §8 | 2, 8, 32, 8 | Chọn method, bề rộng cổng và thời gian xử lý |
| `PARA_CRC_POLY`, `PARA_CRC_INIT`, `PARA_CRC_XOR_OUT` | 32-bit, active bits theo CRC width, poly lẻ | 0x07, 0, 0 | Chọn đa thức và trạng thái đầu/cuối |
| `PARA_CRC_REF_IN`, `PARA_CRC_REF_OUT` | 0 hoặc 1 | 0, 0 | Đổi thứ tự bit đầu vào và kết quả |
| `--seed`, `--case`, `--config` | Theo testlist dự kiến và `verification_plan.md` mục 6 | 20261025, explicit case/config | Chọn dữ liệu ngẫu nhiên, scenario và build |
| `--trace` | Một hay nhiều waveform đã lập kế hoạch | Tắt khi run thường | Thu trace cổng trong khoảng yêu cầu |

Tham số và mặc định trích từ `spec/CRC_Design_Specification.md:268`.

### 4.5 Thư mục

`docs/00_plan`, `models`, `tests`, `env/filelists`, `env/assertions`, `tb`, `scripts`, `runs`, `coverage`, `snapshots`, `dut` dưới một simulation root đã retained.

### 4.6 Giao diện

| Interface | Signals | Direction | Clock | Reset | Protocol | Driver | Observer |
|---|---|---|---|---|---|---|---|
| Clock/reset | `i_clk_crc`, `i_rst_n_crc` [1] | In | CLK-CRC | Mức thấp, đồng bộ | §7 | CrcDriver | Tất cả |
| Generator input | `i_gen_data[D]`, `i_gen_keep[K]`, `i_gen_valid`, `i_gen_last` [1] | In | CLK-CRC | Đình chỉ qua cạnh reset | §6.3 | CrcDriver | CrcMonitor |
| Generator input | `o_gen_data_ready` [1] | Out | CLK-CRC | Theo §6.2 | §6.3 | DUT | CrcMonitor, CrcDriver |
| Generator result | `o_gen_crc[W]`, `o_gen_crc_valid` [1] | Out | CLK-CRC | Theo §6.2 | §6.3 | DUT | CrcMonitor |
| Generator result | `i_gen_crc_ready` [1] | In | CLK-CRC | N/A theo §6.2 | §6.3 | CrcDriver | CrcMonitor |
| Checker input | `i_check_data[D]`, `i_check_keep[K]`, `i_check_valid`, `i_check_last` [1], `i_check_crc[W]` | In | CLK-CRC | Đình chỉ qua cạnh reset | §6.3 | CrcDriver | CrcMonitor |
| Checker input | `o_check_data_ready` [1] | Out | CLK-CRC | Theo §6.2 | §6.3 | DUT | CrcMonitor, CrcDriver |
| Checker result | `o_check_pass`, `o_check_crc_valid` [1] | Out | CLK-CRC | Theo §6.2 | §6.3 | DUT | CrcMonitor |
| Checker result | `i_check_crc_ready` [1] | In | CLK-CRC | N/A theo §6.2 | §6.3 | CrcDriver | CrcMonitor |
| Vectors | Payload, bit count, ref CRC và expected theo ID | Offline | File offline | File replay | Schema planned | crc_model.py | CrcChecks và CrcDriver |
| Host event | Phase, cycle, input handshake, sideband, result valid, ready và value | Internal | Tại cạnh lên và sau eval | Có event reset riêng | Contract trực tiếp | CrcMonitor | CrcChecks |

`D=PARA_DATA_W`, `K=(D+7)/8`, `W=PARA_CRC_W`. Trích từ `spec/CRC_Design_Specification.md:194` đến dòng 214. Signal vô hướng rộng một bit.

### 4.7 Build flow

| Configuration | Filelist | Simulator | Command from SIM_ROOT (planned) | Output |
|---|---|---|---|---|
| M0–M4 | `env/filelists/rtl.f` | Verilator 5.053 | `python scripts/run_crc.py --config M0 --case t_crc_duplex --seed 20261025`. Đổi đúng chữ số method cho M1, M2, M3 hoặc M4. | `runs/RUN_ID` |
| Option/reset matrix | `env/filelists/rtl.f` | Verilator 5.053 | `python scripts/run_crc.py --tier full` | `runs/RUN_ID` |

Runner xác định `SIM_ROOT` từ vị trí script, tìm công cụ native từ PATH hoặc tool-root do cấu hình quy định. Build nhận filelist của package và truyền coverage flags theo metric mà phiên bản đã pin hỗ trợ. Tính khả năng chạy từ checkout sạch ở pilot.

## 5. Component description

### 5.1 run_crc.py

`scripts/run_crc.py` (not implemented).

**Purpose.** Chọn cấu hình, build, kiểm tra mã thoát và lưu receipt cùng hash đầu vào.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không đo STA hoặc chứng minh logic.

### 5.2 crc_model.py

`models/crc_model.py` (not implemented).

**Purpose.** Tính phần dư đa thức độc lập và xuất vector cùng kết quả dự kiến.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không dự đoán handshake hoặc trạng thái nội bộ.

### 5.3 CrcDriver

`tb/crc_main.cpp` (not implemented).

**Purpose.** Điều khiển clock/reset và giữ hai stream đầu vào tới khi được nhận.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Chỉ tạo traffic hợp lệ trong regression dương.

### 5.4 crc_sim_top

`tb/crc_sim_top.sv` (not implemented).

**Purpose.** Truyền tham số và cổng tới DUT, kết nối checker tại biên.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không điều chỉnh giao thức hoặc thay đổi nguồn DUT.

### 5.5 CrcMonitor

`env/crc_monitor.cpp` (not implemented).

**Purpose.** Lấy mẫu cổng thụ động trước/sau cạnh lên và tạo event theo chu kỳ.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không thấy tín hiệu ngoài điểm lấy mẫu.

### 5.6 CrcChecks

`env/crc_checks.cpp` (not implemented).

**Purpose.** So CRC, quyết định, latency và thứ tự. Đếm nghĩa vụ và thu bin chức năng từ event quan sát.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Bổ sung sơ đồ nội bộ sau khi chốt định dạng event tại G1.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không chứng minh hành vi ngoài các cấu hình và chuỗi đã chạy.

### 5.7 crc_port_assert

`env/assertions/crc_port_assert.sv` (not implemented).

**Purpose.** Kiểm tra ổn định và trạng thái pending trên các cổng public của hai kênh.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không đọc nút nội bộ hay đánh giá X lan truyền.

### 5.8 crc_coverage.py

`scripts/crc_coverage.py` (not implemented).

**Purpose.** Phân tích điểm coverage gốc và đối chiếu ID đã được kích hoạt với catalog.

**Interface and clock.** Dùng interface đã mô tả ở mục 4.6 hoặc file/event trong mục 4.3. Cổng DUT dùng CLK-CRC, các công cụ offline không dùng clock mô phỏng.

**Internal diagram.** Figure 1 và Figure 2 mô tả kết nối component. Component không cần thêm hình ở giai đoạn đề xuất.

**Observations.** Bộ đếm chẩn đoán in cùng run record. Mục 8.4 chỉ rõ counter ảnh hưởng verdict.

**Limitations.** Không tự suy ra rằng một điểm chưa hit là unreachable.

## 6. Methodology and reuse

### 6.1 Phương pháp

Scenario tuần tự và đồng thời ghép frame hợp lệ, stall có giới hạn và reset trúng phase. Python sinh vector từ một seed. C++ lấy handshake từ snapshot trước cạnh lên, đánh giá output mới sau cạnh lên. Assertion kiểm tra cổng public. Reset hủy các transaction đang mở theo §7.3. Watchdog và kiểm tra drain bắt frame treo, mất hoặc dư. Đối chứng lỗi thông qua dữ liệu quan sát giả lập hoặc snapshot riêng.

### 6.2 Reuse

| Mechanism | Use |
|---|---|
| Parameterized interface | Top wrapper map sáu nhóm giao diện theo data/keep/CRC width |
| Scenario API | Tổ hợp frame, phase reset hoặc stall theo config đã duyệt |
| Passive use | Monitor nhận snapshot, checker nhận event mà driver đã tách khỏi scoreboard |
| Generators | Giữ script, ma trận và vector manifest cạnh testcase |
| New testcase | Chỉ chọn cấu hình và tổ hợp scenario. Mọi sửa môi trường ghi tại đây khi có. |

### 6.3 Coverage strategy

| Metric | Kind | Target | Measured by | Merged over |
|---|---|---|---|---|
| Line, branch/expression, toggle, FSM có điểm đo | Code | 100% mỗi metric | Verilator, lọc file DUT và giữ type/point/instance raw | Cùng cấu hình trước, sau đó tổng hợp theo định danh tương thích |
| Functional bins | Functional | 100% | CrcChecks và catalog từ vplan | Scenario, seed và config đã khai báo |
| Assertion hits | Non-vacuity | 100% applicable | Assertion hit/attempt/failure counters | Test hợp lệ trên cấu hình áp dụng |
| Requirements | Traceability | 100% | vplan và receipt | Từng nghĩa vụ, không trộn denominator |

- Merge: Dùng `verilator_coverage --write` cho raw database tương thích, báo cáo riêng từng loại điểm, config, instance và tập hợp đã merge.
- Exclusions được giữ ở `coverage/exclusions.md`, có point ID, lý do và bằng chứng, tác động, chủ sở hữu, người phê duyệt và hạn.
- Fast closure: Đo point ID còn thiếu, ưu tiên directed hợp lệ, chạy seed có gain cao và giữ test bắt lỗi ngay cả khi không tăng coverage.

### 6.4 Regression branches

| Tier | Tests | Seeds | Time budget |
|---|---|---|---|
| Smoke | Duplex, reset, known-answer | 20261025 | Theo mục 6.2 trong plan |
| Nightly | Duplex, reset, option M0–M4 | Ba seed đã định trong plan | Theo mục 6.2 trong plan |
| Full | Nightly, parameter, lint, hierarchy và fault qualification | Seed nightly và directed vector | Theo mục 6.2 trong plan |

| Branch | Applies | Command | Seeds | Defect or reason |
|---|---|---|---|---|
| RTL | Yes | `python scripts/run_crc.py --tier full` | Theo bảng tier | Hành vi tại biên stream |
| Netlist | No | N/A | N/A | Chưa có netlist/corner trong baseline G0 |
| Metastability | No | N/A | N/A | Một miền clock (`spec/CRC_Design_Specification.md:246`) |
| X-propagation | No | N/A | N/A | Luồng dual-state của Verilator |

## 7. How to write a test

### 7.1 Mẫu khai báo case

```yaml
  # Testcase  duplex example
  # Purpose:  Verify both result stall directions while checking each frame
  # Priority  high
  # Config    M2 and every matching method configuration
  # Flow      Reset, accept frame pairs, hold first channel, drain, swap roles
  # Checks:   CRC, compare, frame balance, result hold, independent progress
  # Oracle:   VLSIT-CRC-SPEC 0.1 sections 6.3, 9 and 10.4
  # Defect:   Incorrect feedback or output backpressure crossing channels
  # Replay:   python scripts/run_crc.py --config M2 --case t_crc_duplex --seed 20261025
  # Waveform  WF-007 and WF-010 on bounded case windows
case: t_crc_duplex
scenarios: [duplex_hold_both_directions]
```

### 7.2 Build configuration

Driver đọc config runner, tránh hard-code width ở testcase. Seed, trace và scenario chọn qua lệnh. Các cờ build ký nhận trong manifest.

### 7.3 API đề xuất

| Call | Purpose |
|---|---|
| `duplex_hold_both_directions` | Thực hiện hai hướng stall và đợi đúng completion, dùng watchdog |
| `reset_in_phase` | Reset tại idle, active hoặc pending và sau đó drain |
| `check_event` | So expected và actual tức thời, tăng hit hoặc lưu lỗi cùng ID |

### 7.4 Quy tắc

1. Check mọi CRC, quyết định, latency và số frame. Đọc kỳ vọng từ đặc tả.
2. Chỉ đưa stimulus hợp lệ vào regression dương. Case âm riêng phải khai báo điều kiện bị vi phạm và expected diagnostic.
3. Khai báo seed, watchdog, các checkpoint và waveform trong testlist. Fix được kiểm tra bằng fail-before/pass-after trên baseline riêng.

### 7.5 Ví dụ kết hợp

Chọn `duplex_hold_both_directions`. Giữ generator result-ready thấp, đưa checker một frame match rồi nhận result; trả generator result-ready cao và đổi vai với checker mismatch. Check đầu ra bị giữ, kết quả bên kia được nhận với latency đã định và tất cả các frame đúng thứ tự.

### 7.6 Chạy testcase

```powershell
python scripts/run_crc.py --config M2 --case t_crc_duplex --seed 20261025
python scripts/run_crc.py --tier full
```

Runner thực thi và giữ log có argv, stderr/stdout, seed, exit code.

### 7.7 Checklist

| # | Question |
|---|---|
| 1 | Testcase ghi purpose, flow, priority, replay và waveform? |
| 2 | Mỗi checkpoint có event và check thực thi? |
| 3 | Expected value đối chiếu được với vị trí trong đặc tả? |
| 4 | Có đối chứng cố ý sai giá trị hoặc sai timing ở test có rủi ro cao? |
| 5 | Kết quả drain và watchdog đếm được mọi frame? |
| 6 | Có trace hash và testcase nằm trong testlist? |

### 7.8 Seed, replay và self-check

Configure, reset, run, drain, completion check, verdict. Mỗi thao tác ngẫu nhiên dùng seed của case, in `SEED=N`, ghi trong receipt và replay bằng `--seed`. Reusable scenarios lấy options từ config. Quy tắc self-check so trong run và kết thúc với error count.

## 8. How correctness is ensured

### 8.1 Oracles

| Oracle | Source | Reads | Detects | What it cannot detect |
|---|---|---|---|---|
| Python remainder | `spec/CRC_Design_Specification.md:284` | Frame bitstream và tham số | CRC và giá trị tham chiếu checker | Sai timing, stall và reset |
| CrcChecks | `spec/CRC_Design_Specification.md:318`, `spec/CRC_Design_Specification.md:352` | Expected vector, event đã nhận | CRC/compare, missing/duplicate, latency | Timing giữa các điểm lấy mẫu |
| Port checks | `spec/CRC_Design_Specification.md:218`, `spec/CRC_Design_Specification.md:342` | Port/phase và reset | Sai semantics handshake và stall | Lỗi nội bộ không lộ ở biên |

### 8.2 Qualification

| Oracle part | Qualification | Result |
|---|---|---|
| Model | Known-answer độ rộng nhỏ. W=3, poly=3, init=0, payload là bit 1. Chia x³ cho x³+x+1 cho remainder 3; phản xạ ra 6; XOR mask 1 ra 7 (§9). | [6/6 pass](../../runs/20261216T134711.461187Z/model_qualification.json) |
| Monitor/checkers | Sai CRC, quyết định, kết quả đang stall và mất valid. | [4/4 bị phát hiện](../../runs/20261216T134711.461187Z/results.json) |
| Coverage parser | So raw union từ receipt với output verilator_coverage. | [Merge trùng tập hit](../../runs/20261216T134711.461187Z/coverage_final/merge.log) |

### 8.3 Allowance rule

Không cần allowance runtime cho traffic dương. Kiểm tra tham số âm có expected diagnostic và build dương đối chứng. Coverage exclusion được duyệt riêng và báo song song raw coverage.

### 8.4 Pass rule

Runner kiểm tra mã thoát lệnh, verdict, số frame/điều kiện kiểm tra, zero errors, không có timeout và drain đầy đủ. Compile exit code 0 chỉ xác nhận bước compile. Quá trình thu evidence bắt các checkpoint chưa hit, gap, và sai lệch inventory. Xem tb/crc_main.cpp:198 và scripts/run_crc.py:246 trong gói retained.

### 8.5 Evidence

Lưu tool version, lệnh và args, seed, configuration, input hash, log, waveform trong cửa sổ định trước, raw coverage, assertion counters và run receipt. Replay dùng cùng hash và một run directory mới.

### 8.6 Fail-before / pass-after

Giữ log đầu tiên của lỗi; dùng cùng case và seed trên snapshot có lỗi và snapshot đã sửa. Với đối chứng mô hình, lưu mutant ID, kiểu lỗi và checkpoint phát hiện.

### 8.7 Residual risk

Chạy hữu hạn theo width/options được chọn. Không có STA, X propagation hay chứng minh tổng quát. Counter có thể đạt coverage mà chưa phân biệt mọi lỗi số học, nên dùng oracle độc lập và đối chứng.

### 8.8 Assertions and checkers

| Checker | Interface | Bind target | Parameters | Assertion IDs | Requirements | Reset and disable | Hit count |
|---|---|---|---|---|---|---|---|
| CrcChecks::observe | generator/checker streams | Host monitor callback trên cổng top Vcrc | data, keep, CRC width | a_input_holds, a_result_holds, a_pending_blocks | REQ-IF-002, REQ-IF-003 | Xóa expectation khi reset được lấy mẫu | Tổng checks và bins trong log, số hit riêng từng property chưa xuất |
| CrcChecks | monitored event | Host callback trên top DUT public ports | method/width/reset phase | a_no_early_or_duplicate, a_peer_progress, a_sampled_reset | REQ-IF-001, REQ-IF-005, REQ-RESET-001 | Check reset riêng, hủy frame và result đang pending tại cạnh reset | Counter theo property và channel |

Unexercised checker được ghi là coverage gap và làm nghĩa vụ tương ứng chưa đạt.

### 8.9 Scoreboard

| Scoreboard/model | Transactions | Expected side | Actual side | Matching rule | End-of-test check | Error count |
|---|---|---|---|---|---|---|
| CrcChecks và crc_model.py | Generator CRC và checker decision | Offline model theo frame và tham số | CrcMonitor, chỉ sau accepted final và tại result edge | Thứ tự trên từng channel, frame ID ghép khi accepted final; reset đánh dấu canceled | Empty queues; accepted frames bằng retired + canceled, không có result unmatched | crc_errors, compare_errors, timing_errors, frame_errors |

## 9. Test inventory

| Test | Main checkpoints | Waveform | Result |
|---|---|---|---|
| t_crc_duplex | CRC, order, compare, holding, independence, lane, latency | VCD seed đầu cho 5 methods | 15 pass |
| t_crc_reset | reset, framing, hold, independence, init | VCD nhóm R11, seed đầu | 43 pass gồm bổ sung |
| t_crc_options | option CRC, compare, framing, equivalence, lane | VCD seed đầu mỗi config | 82 pass gồm chunk lẻ |
| t_crc_static | hierarchy, legal/illegal params, lint, rule checker | Static records | 5 lint/hierarchy pass, 21 tham số âm pass, 1 rule check fail |

## 10. Results

### 10.1 Summary

| Campaign | Date | Tests or rows | Pass | Fail | Not evidenced |
|---|---|---:|---:|---:|---:|
| [Regression](../../runs/20261216T134711.461187Z/results.json) | 2026-12-16 | 111 | 111 | 0 | 0 |
| [Reset extension](../../runs/20261216T134711.461187Z/reset_extension/results.json) | 2026-12-16 | 27 | 27 | 0 | 0 |
| [Chunk lẻ](../../runs/20261216T135216.126738Z/results.json) và [reset](../../runs/20261216T135216.126738Z/reset_extension/results.json) | 2026-12-16 | 2 | 2 | 0 | 0 |
| [Static](../../runs/20261216T134711.461187Z/static/results.json) | 2026-12-16 | 27 | 26 | 1 | 0 |

### 10.2 Failing tests

| Test | First failure line | Checker | Triage status |
|---|---|---|---|
| t_crc_static | [rules.log:5](../../runs/20261216T134711.461187Z/static/rules.log#L5) | VLSIT RTL rule checker | BUG-001–003 trong [bug report](../bug_report.md) |

## 11. Coverage and assertion status

| Kind | Status | Evidence |
|---|---|---|
| Code coverage raw | Line 419/432, branch 687/748, expression 706/708, toggle 24.756/25.042. Không sinh điểm FSM. | [Summary](../../runs/20261216T134711.461187Z/coverage_final/summary.json) |
| Code coverage theo điểm nguồn | Line 58/58, branch 108/108, expression 74/74, toggle 9.400/9.436 | [Coverage report](../../runs/20261216T134711.461187Z/coverage_final/report.md) |
| Functional simulation | 739/739 bin | [Catalog](../../runs/20261216T134711.461187Z/coverage_final/functional_bins.json) |
| Assertion/monitor | C++ boundary checks active. 4/4 đối chứng lỗi được phát hiện. Bảng non-vacuity riêng theo property chưa xuất. | [Kết quả mô phỏng](../../runs/20261216T134711.461187Z/results.json) |
| Requirement obligations | 20 passing, 1 failing | [vplan.csv](vplan.csv) |

## 12. Known gaps and inconsistencies

### 12.1 Inconsistencies

1. `spec/CRC_Design_Specification.md:428` mô tả testbench legacy. `spec/CRC_Design_Specification.md:432` và G0 thống nhất scope top hiện tại. `verification/tests/run_flow.py:110` tham chiếu harness C++ chưa tìm thấy trong checkout.
2. Phương án G1 mục 4–5 đề xuất wrapper và SV bind. `tb/crc_main.cpp:205` dùng model top trực tiếp và C++ boundary checker.
3. Rule checker báo không đạt REQ-RTL-001. Xem [log static](../../runs/20261216T134711.461187Z/static/rules.log#L5) và [bug report](../bug_report.md).

### 12.2 Gaps

| Gap | Effect |
|---|---|
| Coverage raw còn 362 điểm | [Audit theo từng điểm](../../runs/20261216T134711.461187Z/coverage_final/uncovered_audit.json) xác định nhánh cố định và toggle không thể đổi theo miền hợp lệ. Chưa áp dụng exclusion. |
| Tên leaf trong Verilator có wildcard | Báo cáo giữ tên hierarchy công cụ phát và không tách leaf khi raw đã gộp. |
| Per-property counters, formal và STA | Chưa có kết quả theo schema closure cho mỗi assertion, proof toàn trạng thái hoặc timing closure. |
| Resource/replay | Có log wall-clock và dung lượng đĩa. Peak RAM chưa đo. Replay từ build mới chỉ chạy một testcase/seed. |

## 13. Risks and recommendations

| Risk | Check | Owner |
|---|---|---|
| Lấy samples nhầm pha trong clock | Qualification event trace và một waveform cho first frame và stall trước regression | DV |
| Bộ lọc merge làm ẩn điểm chưa hit | Giữ coverage thô, đối chiếu danh mục points theo metric/config/hierarchy và audit hậu merge | DV |
| Sai hợp đồng elaboration âm | Chạy cấu hình dương đối chứng giữa các build âm | DV |

## 14. Approval

| Issue | Version | Reviewer | Date | Disposition | Comments |
|---|---|---|---|---|---|
| design (G1) | 0.1 | Nguyễn Quân | 2026-12-16 | Approved in chat | [Quyết định G1](signoff.md), C++ + Python |
| as-built | 0.2 | Pending | Pending | Pending | Raw coverage và coding rules còn điểm mở. |

## Appendix A - Reproduction

```powershell
python $env:VLSIT_DV_PLAN_TOOL check docs/00_plan/vplan.csv --spec-index docs/00_plan/requirements.txt
python $env:VLSIT_DV_PLAN_TOOL matrix docs/00_plan/vplan.csv
```

Các lệnh mô phỏng ở mục 7.6 và [README](../../README.md). [Cold replay receipt](../../runs/20261216T134711.461187Z/cold_replay_receipt.json) đối chiếu SHA-256 của vector, waveform và coverage giữa M2 ban đầu và build/run fresh. [Kiểm tra hash](../../runs/20261216T134711.461187Z/integrity_check.json) ghi các baseline và per-case artifacts đã xác minh.
