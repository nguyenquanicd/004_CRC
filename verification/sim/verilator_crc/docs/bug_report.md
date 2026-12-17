# 004_CRC Bug Report

| Item | Value |
|---|---|
| Document | docs/bug_report.md |
| IP | 004_CRC, m_crc_engine, RTL snapshot 6528d592916a8d4a9fb0 |
| Version | 0.4 |
| Date | 2026-12-17 |
| Status | RTL fixes recorded. Open items await engineer closure. |
| Author | Codex, GPT-6 |
| Companion documents | docs/verification_report.md và campaign static |

**How to read this report.** Từng mục gom các vị trí có chung dạng lỗi và giữ nguyên từng vị trí được công cụ báo. `Pending` là chưa có quyết định từ kỹ sư.

Kết quả kiểm tra lại cả ba bản sửa trên RTL hiện tại nằm trong [báo cáo xác minh và cải tiến CRC](../../../../review/crc_followup_20261217/followup.md).

## 1. Index

| Bug ID | Title | Severity | Classification | Proposed action | Engineer Confirmation | Status |
|---|---|---|---|---|---|---|
| BUG-001 | Toán tử phần dư trong RTL | Medium | RTL defect | Fix RTL | Pending | Open |
| BUG-002 | Ưu tiên ghi reg_crc_valid nằm trong hai câu lệnh độc lập | Medium | RTL defect | Fix RTL | Pending | Open |
| BUG-003 | HIE-02 báo cấu trúc tại wrapper m_crc_check | Low | RTL defect | Fix RTL | Pending | Open |

## 2. Summary

| Item | Count |
|---|---:|
| Bugs | 3 |
| Medium | 2 |
| Low | 1 |
| Pending confirmation | 3 |
| Fixes recorded, awaiting closure | 3 |
| Closed | 0 |

## 3. Bugs

### BUG-001 Toán tử phần dư trong RTL

| Field | Value |
|---|---|
| ID | BUG-001 |
| Title | Toán tử phần dư trong RTL |
| Level | block |
| Found by | VLSIT RTL rule checker |
| Testcase | t_crc_static, baseline RTL của cả năm methods |
| Seed | not random |
| Log | `runs/20261216T134711.461187Z/static/rules.log:5` |
| Reproduction | `python scripts/crc_static.py runs/20261216T134711.461187Z --rule-checker $env:VLSIT_RTL_RULE_CHECKER` trên campaign tái tạo; argv nguyên bản trong log. |
| Symptom | Rule checker trả 8 lỗi ARI-05. Bảy vị trí khai báo/tính tham số và một vị trí tính bit offset trong method 3. |
| Expected | Đặc tả yêu cầu VLSIT RTL v2 tại `spec/CRC_Design_Specification.md:131` và `spec/CRC_Design_Specification.md:389`. ARI-05 áp dụng cả biểu thức hằng trong elaboration. |
| Root-cause analysis | `rtl/m_crc_engine.sv:81`, `rtl/m_crc_engine.sv:93`, `rtl/m_crc_engine.sv:96`, `rtl/m_crc_initial_value.sv:52`, `rtl/m_crc_parallel.sv:51`, `rtl/m_crc_parallel_crcw.sv:58`, `rtl/m_crc_parallel_crcw.sv:161`, `rtl/m_crc_parallel_full.sv:51` dùng phép lấy phần dư. Kiểm tra tính chia hết tĩnh khác với phép modulo 8 của đường dữ liệu. |
| Evidence | [Rules log](../runs/20261216T134711.461187Z/static/rules.log) và [findings](../runs/20261216T134711.461187Z/static/rules.md). Phát hiện static. |
| Classification | RTL defect |
| Confidence | FACT |
| Severity | Medium |
| Proposed action | Fix RTL. Nếu phê duyệt, thay phép toán bằng các biểu thức tương đương theo miền toán hạng, rồi so elaboration âm/dương và chạy lại regression. Đối chứng fail-before là 8 lỗi ARI-05 trong log. |
| Conclusion | Lỗi tuân thủ quy tắc. Kết quả mô phỏng hiện có chưa cho thấy sai CRC từ các biểu thức này. |
| Engineer Confirmation | Pending |
| Engineer | |
| Date | |
| Fix and verification evidence | Đã sửa 2026-12-17. Kiểm tra chia hết cho 8 viết thành `(PARA_DATA_W & (LPARA_BITS_PER_BYTE - 32'd1)) == 32'd0` (`m_crc_engine.sv:81,93`, `m_crc_initial_value.sv:52`, `m_crc_parallel.sv:51`, `m_crc_parallel_crcw.sv:58`, `m_crc_parallel_full.sv:55`). Kiểm tra chia hết cho `LPARA_CAL_W` viết thành `((PARA_DATA_W / LPARA_CAL_W) * LPARA_CAL_W) == PARA_DATA_W` (`m_crc_engine.sv:96`; `LPARA_CAL_W` đã kẹp ≥ min nên không chia cho 0). Bit offset method 3 viết thành `w_bit_ord & (LPARA_BITS_PER_BYTE - 32'd1)` (`m_crc_parallel_crcw.sv:161`). Bằng chứng: [rules.log](../runs/20261216T202419.664388Z/static/rules.log) không còn ARI-05 (trước: 8); elaboration dương M0–M4 và lint đạt, 21/21 cấu hình tham số âm vẫn bị từ chối, giống baseline; regression full [runs/20261216T202419.664388Z](../runs/20261216T202419.664388Z) 118/118 accepted (114 pass, 4 fault injection bị bắt). |
| Resolution | |
| Status | Open |

### BUG-002 Ưu tiên ghi reg_crc_valid nằm trong hai câu lệnh độc lập

| Field | Value |
|---|---|
| ID | BUG-002 |
| Title | Ưu tiên ghi reg_crc_valid nằm trong hai câu lệnh độc lập |
| Level | block |
| Found by | VLSIT RTL rule checker |
| Testcase | t_crc_static, baseline RTL của cả năm methods |
| Seed | not random |
| Log | `runs/20261216T134711.461187Z/static/rules.log:13` |
| Reproduction | `python scripts/crc_static.py runs/20261216T134711.461187Z --rule-checker $env:VLSIT_RTL_RULE_CHECKER` trên campaign tái tạo; argv nguyên bản trong log. |
| Symptom | Rule checker báo COM-13 cho cả năm method. Đường xóa valid khi handshake và đường set valid khi hoàn tất là các câu lệnh độc lập trong cùng tiến trình. |
| Expected | REQ-RTL-001 tại `spec/CRC_Design_Specification.md:131` và COM-13/P37 yêu cầu ưu tiên viết trong một selection statement. |
| Root-cause analysis | `rtl/m_crc_initial_value.sv:173`, `rtl/m_crc_parallel.sv:168`, `rtl/m_crc_parallel_crcw.sv:195`, `rtl/m_crc_parallel_full.sv:184`, `rtl/m_crc_serial.sv:128` gán state kết quả trong các nhánh độc lập với phần xóa valid. Thứ tự câu lệnh xác định ưu tiên nếu về sau các điều kiện giao nhau. |
| Evidence | [Rules log](../runs/20261216T134711.461187Z/static/rules.log) và [findings](../runs/20261216T134711.461187Z/static/rules.md). Phát hiện static. |
| Classification | RTL defect |
| Confidence | FACT |
| Severity | Medium |
| Proposed action | Fix RTL. Nếu phê duyệt, viết lại ưu tiên một cách tường minh. Chạy lại rule check, testcase giữ result, reset pending, tiến triển độc lập và latency trên năm method. |
| Conclusion | Lỗi compliance, chưa quan sát lỗi phát hoặc mất result trong regression. |
| Engineer Confirmation | Pending |
| Engineer | |
| Date | |
| Fix and verification evidence | Đã sửa 2026-12-17. Trong cả năm method, `reg_crc_valid` tách khỏi tiến trình chính sang `always_ff p_ff_crc_valid` riêng với một chuỗi `if / else if` tường minh: reset → set khi `w_crc_done` → clear khi `reg_crc_valid && i_crc_ready`. Set ưu tiên hơn clear, đúng với hành vi cũ (phép gán sau thắng). `w_crc_done` là đúng điều kiện hoàn tất cũ của từng method; với `m_crc_parallel_full` có thêm `~((PARA_SW_CFG != 32'd0) & i_job_start)` để giữ nguyên hành vi của nhánh `i_job_start`. Bằng chứng: [rules.log](../runs/20261216T202419.664388Z/static/rules.log) không còn COM-13 (trước: 5); regression full [runs/20261216T202419.664388Z](../runs/20261216T202419.664388Z) 118/118 accepted, gồm t_crc_reset, t_crc_duplex (giữ result khi stall, latency) và t_crc_options. |
| Resolution | |
| Status | Open |

### BUG-003 HIE-02 báo cấu trúc tại wrapper m_crc_check

| Field | Value |
|---|---|
| ID | BUG-003 |
| Title | HIE-02 báo cấu trúc tại wrapper m_crc_check |
| Level | block |
| Found by | VLSIT RTL rule checker |
| Testcase | t_crc_static, baseline RTL của cả năm methods |
| Seed | not random |
| Log | `runs/20261216T134711.461187Z/static/rules.log:18` |
| Reproduction | `python scripts/crc_static.py runs/20261216T134711.461187Z --rule-checker $env:VLSIT_RTL_RULE_CHECKER` trên campaign tái tạo; argv nguyên bản trong log. |
| Symptom | Rule checker báo một cảnh báo HIE-02 tại wrapper m_crc_check có cả instance và logic capture reference. |
| Expected | HIE-02 áp dụng design top. Kiến trúc của IP mô tả top và checker wrapper tại `spec/CRC_Design_Specification.md:396` đến 409. |
| Root-cause analysis | `rtl/m_crc_engine.sv:131` có generate và các instance. `rtl/m_crc_check.sv:93` giữ CRC tham chiếu trong wrapper ở cấp dưới, nên cần xác nhận rule checker có phân biệt đúng top của campaign với module con. |
| Evidence | [Rules log](../runs/20261216T134711.461187Z/static/rules.log) và [findings](../runs/20261216T134711.461187Z/static/rules.md). Phát hiện static. |
| Classification | RTL defect |
| Confidence | INFERENCE |
| Severity | Low |
| Proposed action | Need more info. Xác nhận phạm vi HIE-02 với người sở hữu rule. Rerun rule checker nhận diện top m_crc_engine hoặc duyệt thay đổi structure nếu rule áp dụng cả wrapper. |
| Conclusion | Cảnh báo được giữ nguyên trong kết quả static và chờ kỹ sư phân loại. |
| Engineer Confirmation | Pending |
| Engineer | |
| Date | |
| Fix and verification evidence | Đã sửa 2026-12-17 theo yêu cầu của kỹ sư (không waive). Phân tích ban đầu: HIE-02 nhắm vào structural top; `m_crc_engine` sạch HIE-02, và §14.2 cũ giao capture/so sánh cho `m_crc_check`, nên cảnh báo được xem là tool issue. Tuy nhiên đặc tả cũng yêu cầu "Keep functional logic in child modules", nên chọn sửa cấu trúc. Thanh ghi `reg_check_crc_ref`, phép so sánh pass/fail và các đường pass-through ready/valid được chuyển nguyên vẹn sang module lá mới `rtl/m_crc_check_compare.sv` (instance `u_crc_check_compare`); `rtl/m_crc_check.sv` giờ chỉ chứa instance method và instance so sánh, giống `m_crc_gen`. Timing và hành vi không đổi. Cập nhật kèm: `rtl/filelist.f`, `env/filelists/rtl.f`, kiểm tra hierarchy trong `scripts/crc_static.py`, và bảng §14.2 trong `spec/CRC_Design_Specification.md`. Bằng chứng: [rules.log](../runs/20261216T203357.924199Z/static/rules.log) báo HIE-02 clean (trước: 1 WARN); hierarchy, elaboration và lint đạt cho M0–M4; 21/21 cấu hình tham số âm bị từ chối; regression full [runs/20261216T203357.924199Z](../runs/20261216T203357.924199Z) 118/118 accepted (114 pass, 4 fault injection bị bắt). |
| Resolution | |
| Status | Open |

## 4. Closing rules

Kỹ sư ghi quyết định, tên, ngày, cơ sở và bằng chứng kiểm tra lại. Đóng một mục khi đã có resolution và bằng chứng tương ứng.
