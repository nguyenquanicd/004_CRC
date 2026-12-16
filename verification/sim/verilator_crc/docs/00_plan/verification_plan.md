# Kế hoạch xác minh 004_CRC bằng Verilator

## 1. Phạm vi phê duyệt

| Mục | Giá trị |
|---|---|
| Cấp xác minh | Block, Configurable Cyclic Redundancy Check (CRC) Engine |
| Đặc tả đề xuất | [VLSIT-CRC-SPEC 0.1, Draft](../../../../../spec/CRC_Design_Specification.md#L1), SHA-256 `5f95d3c9291022c1e9ff806d70673577cd22eaa8d2069f4a3f1bf40e83fea729` |
| Thiết kế cần xác minh | `m_crc_engine` với generator và checker độc lập, method 0–4 |
| Baseline kho CRC | `f1c6ef07e769e82c79d86890c1e414199df6e2eb`. Chốt filelist và hash nguồn thực tế ở bước tích hợp. |
| Giao thức | Ready/valid riêng của IP theo §6.3. Không áp dụng profile CRC hay bus ngoài theo §2.2–2.3. |
| Truy vết | [vplan.csv](vplan.csv), [requirements.txt](requirements.txt) và [biên bản gate](signoff.md) |
| G0 | Nguyễn Quân duyệt phương án A ngày 2026-12-16. Xem [quyết định nguyên văn](signoff.md). |

## 2. Cấu hình

| Nhóm | Phạm vi dự kiến | Căn cứ |
|---|---|---|
| Baseline tương đương | M0 dùng beat 1 bit. M1–M4 dùng beat 32 bit. CRC rộng 8 bit, poly 0x07, init/xorout 0, tắt phản xạ, chunk 8 bit. Lặp cùng payload và tùy chọn qua cả năm methods. | §8–10, ASM-001 |
| Ma trận tùy chọn | Hai chiều phản xạ đủ bốn tổ hợp. Init/xorout bằng 0 và khác 0. CRC rộng 2 và 32 bit, data rộng 8 và 256 bit tại các method tương thích, polynomial lẻ và các ràng buộc §8. Bao gồm method 3 với chunk không byte-aligned khi thỏa §8. | §8–9 |
| Reset | M0–M4, init khác 0, cùng clock và reset đồng bộ mức thấp. | §7.3, §10.1 |
| Kiểm tra elaboration | Một cấu hình dương trước mỗi nhóm lỗi. Duyệt method, width, polynomial, bit cao của init/XOR, cờ reflection, quan hệ width và chunk. Xác định lỗi ở elaboration; lỗi testbench hoặc lỗi thực thi sau khởi động không đạt. | §8 và §12, ERR-001 |
| Giới hạn | Mục tiêu 100% áp dụng cho điểm đo và các bin đã chốt từ ma trận chọn. STA, diện tích, công suất và môi trường tích hợp thuộc phạm vi SoC. | §13, §15, DEP-001 |

## 3. Phân bổ phương pháp

- Mô phỏng có đối chiếu mô hình cho CRC, kiểu lane, latency và quyết định checker (REQ-FUNC-001–003, REQ-IF-004).
- Kiểm tra theo chu kỳ và đếm heartbeat của assertion/checker cho truyền nhận, reset, giữ kết quả và độc lập giữa hai kênh (REQ-IF-001–003, REQ-IF-005, REQ-RESET-001).
- Elaboration và kiểm tra cấu trúc cho selector, giá trị tham số. Lint/rule checker cho baseline RTL (REQ-PARAM-001–002, REQ-RTL-001).

### 3.1. Chức năng và testcase

| Function | Combined tests | Single-function tests | Status |
|---|---|---|---|
| hierarchy | - | t_crc_static | no combination: Independent elaboration and static tool checks |
| parameter_guard | - | t_crc_static | no combination: Independent elaboration and static tool checks |
| rtl_rules | - | t_crc_static | no combination: Independent elaboration and static tool checks |
| equivalence | t_crc_duplex | t_crc_options | combined covered |
| arithmetic | t_crc_duplex; t_crc_reset | t_crc_options | combined covered |
| compare | t_crc_duplex | t_crc_options | combined covered |
| framing | t_crc_duplex; t_crc_reset | t_crc_options | combined covered |
| input_stall | t_crc_duplex | - | combined covered |
| result_stall | t_crc_duplex; t_crc_reset | - | combined covered |
| lane_order | t_crc_duplex | t_crc_options | combined covered |
| independence | t_crc_duplex; t_crc_reset | - | combined covered |
| reset | t_crc_reset | - | combined covered |

## 4. Failure modes

| ID | Dạng lỗi | Kích thích | Cách phát hiện |
|---|---|---|---|
| FM-001 | Sai CRC hoặc quyết định giữa các phương pháp | Chạy cùng payload và cấu hình CRC trên methods 0–4 | So từng kết quả với mô hình độc lập và so chéo |
| FM-002 | Sai seed, đa thức, thứ tự bit, augmentation, final XOR hoặc latency | Thay đổi option, width, payload và số bit hợp lệ | So CRC từng frame và số chu kỳ từ final beat |
| FM-003 | Lấy nhầm CRC tham chiếu hoặc quyết định sai | Đổi reference quanh final handshake, kiểm tra match và mismatch | So quyết định theo giá trị đã nhận |
| FM-004 | Mất, lặp hoặc trả kết quả sớm | Frame một beat và nhiều beat, có khoảng trống và truyền liên tục | Cân đối số frame nhận, kết quả bắt đầu và kết quả được nhận |
| FM-005 | Tiêu thụ `last` khi chưa handshake | Đưa final beat lúc `ready=0` và giữ các sideband | Kiểm tra ổn định khi stall và số lần nhận |
| FM-006 | Kết quả đổi lúc bị giữ hoặc kênh nhận frame sớm | Giữ result-ready thấp, đồng thời đưa frame tiếp theo | Kiểm tra result ổn định và input-ready bị chặn theo hợp đồng |
| FM-007 | Sai số byte/bit tham gia hoặc thứ tự lane | Dùng mask full và mọi prefix ở các width chọn; đổi byte bị che | CRC so với đúng payload đã được qualifier |
| FM-008 | Stall từ kênh này lan sang kênh kia | Giữ riêng kết quả từng kênh trong khi kênh kia chạy | Kênh còn lại nhận và hoàn tất frame theo latency của chính nó |
| FM-009 | Còn frame/kết quả cũ sau reset | Reset idle, đang xử lý và đang giữ kết quả | Kiểm tra cạnh reset, full drain và CRC của frame mới |
| FM-010 | Elaboration tạo nhầm hoặc dư số method | Elaborate lần lượt 5 selector | Kiểm tra đúng leaf dưới mỗi wrapper và không có method khác |
| FM-011 | Bộ kiểm tra tham số bỏ sót tổ hợp không hợp lệ | Cặp cấu hình hợp lệ và biến thể chỉ sai một điều kiện | Kiểm tra lỗi ở elaboration và đối chứng hợp lệ |
| FM-012 | Sai hoặc bỏ sót các quy tắc RTL | Chạy lint theo selector và rule checker với baseline REF-003 | Kiểm tra chẩn đoán và mã thoát |

## 5. Môi trường và công cụ

Nguyễn Quân duyệt Verilator với harness C++ và mô hình vector Python tại G1. Mô hình tính phần dư đa thức trên GF(2) theo §9. Monitor tính frame từ handshake quan sát, scoreboard ghép theo thứ tự trong từng kênh, và kiểm tra riêng latency §10.4. Xem [thiết kế](dv_spec.md) và [quyết định](signoff.md). Dùng driver cục bộ cho giao thức nội bộ.

Verilator và `verilator_coverage` từ OSS CAD Suite đều báo bản 5.053 devel, revision `v5.052-352-gc265bd444` (mod). Python 3.12 và G++ 16.2.0 có sẵn. Thư mục xác minh mới nằm ở `verification/sim/verilator_crc/` theo bố cục của dự án. Các kết quả legacy ở `verification/tests/sanity/` chỉ dùng để nhận diện luồng cũ. Budget đề xuất là một job build hoặc mô phỏng tại một thời điểm, trace theo cổng và cửa sổ testcase. Đo peak RAM và kích thước artifact ở pilot rồi chốt budget trước regression.

## 6. Testcase, checkpoint và waveform

| Ưu tiên | Testcase | Checkpoint dự kiến | Waveform |
|---:|---|---|---|
| 1 | `t_crc_duplex` | `chk_cross_method`, `chk_crc`, `chk_latency`, `chk_compare`, `chk_framing`, `chk_input_stall`, `chk_result_hold`, `chk_lane_order`, `chk_independent` | WF-002–005, WF-007–010 |
| 2 | `t_crc_reset` | `chk_reset`, `chk_framing`, `chk_result_hold`, `chk_independent`, `chk_crc` | WF-001 |
| 3 | `t_crc_options` | `chk_cross_method`, `chk_crc`, `chk_latency`, `chk_compare`, `chk_framing`, `chk_lane_order` | WF-006 |
| 4 | `t_crc_static` | `chk_selected_gen_leaf`, `chk_selected_check_leaf`, `chk_unselected_absent`, `chk_valid_params`, `chk_invalid_params`, `chk_lint`, `chk_rtl_rules` | Log và dữ liệu elaboration |

Giữ riêng từng waveform WF-001–010 theo §10.3 và ASM-009. Các checkpoint chỉ được tính khi có kích thích thích hợp và ghi số lần check thành công, lỗi, hủy do reset hoặc chưa chạy. Dùng quan sát ở cạnh lên để xác định acceptance, sau khi cập nhật tuần tự để xác định cạnh xuất hiện result-valid và reset state.

### 6.1a. Testcase và chức năng

Order: combined tests first, the test with the most functions first (R-246).

| Order | Test | Kind | Test type | Priority | Functions exercised | Count | Interaction checked | Requirements |
|---:|---|---|---|---|---|---:|---|---|
| 1 | t_crc_duplex | combined | combined | high | equivalence; arithmetic; compare; framing; input_stall; result_stall; lane_order; independence | 8 | Queue legal frames on both channels; hold each result independently while the opposite channel accepts and completes frames. | REQ-FUNC-001; REQ-FUNC-002; REQ-FUNC-003; REQ-IF-001; REQ-IF-002; REQ-IF-003; REQ-IF-004; REQ-IF-005 |
| 2 | t_crc_reset | combined | combined | high | reset; framing; result_stall; independence; arithmetic | 5 | Assert shared reset during frame processing and while results are stalled; verify each channel starts the next frame with fresh state. | REQ-RESET-001; REQ-IF-001; REQ-IF-003; REQ-IF-005; REQ-FUNC-002 |
| 3 | t_crc_options | single | constrained_random | high | equivalence; arithmetic; compare; framing; lane_order | 5 | - | REQ-FUNC-001; REQ-FUNC-002; REQ-FUNC-003; REQ-IF-001; REQ-IF-004 |
| 4 | t_crc_static | single | directed | high | hierarchy; parameter_guard; rtl_rules | 3 | - | REQ-PARAM-001; REQ-PARAM-002; REQ-RTL-001 |

### 6.2. Regression

| Nhóm | Scope | Seed | Giới hạn dự kiến |
|---|---|---|---|
| Smoke | Method 2 baseline, duplex và reset; known-answer model self-test | 20261025 | 60 giây mô phỏng mỗi case |
| Nightly | M0–M4 baseline, options và reset | 20261025, 20261026, 20261027 | 60 giây mô phỏng mỗi case |
| Full | Nightly, ma trận width/option, elaboration âm/dương, lint, đối chứng lỗi và thu waveform | Seed nightly và vector xác định | 60 giây mô phỏng mỗi case, 600 giây build, hiệu chỉnh sau pilot |

## 7. Kiểm tra thuộc tính

Dùng simulation assertion cho ổn định dữ liệu khi stall, đúng thời điểm nhận `last`, giữ kết quả, hủy frame bởi reset và tiến triển độc lập. Theo §15.4, đặc tả cho phép simulation assertion cho các invariant đã nêu. Formal proof chưa được đo. Kết quả simulation có giới hạn bởi số chu kỳ và các cấu hình đã chạy.

## 8. Mô hình coverage

- Functional bins theo method, loại độ dài frame, mọi prefix hợp lệ của width đã chọn, match/mismatch, bốn cặp reflection, init/XOR bằng 0 hoặc khác 0, reset theo phase, stall và tiến triển theo cả hai hướng.
- Assertion/checkpoint bins tính riêng số lần điều kiện thật sự được kiểm tra, gồm output stall của từng kênh, final beat đang stall, reset đang xử lý hoặc đang pending và tiến triển kênh bên kia.
- Thêm vector hướng coverage bằng payload xen kẽ `0x00`, `0xff`, walking-one/walking-zero, rồi sinh ngẫu nhiên toàn miền byte với mask và handshake hợp lệ. Đo gain theo point ID, configuration và instance.
- Đối chứng lỗi trên luồng kiểm tra hoặc bản sao riêng, gồm sai CRC, sai so sánh và kết quả đổi trong lúc stall. Đo lỗi bị phát hiện theo nhóm đã chốt.
- Mask không hợp lệ thuộc ngoài hợp đồng §6.3 và §12. Check driver phát hiện mask lỗi. Hành vi đầu ra với kích thích này cần đặc tả riêng nếu đưa vào phạm vi.

## 9. Mục tiêu coverage và điều kiện đạt

| Mục | Mục tiêu | Cách tính |
|---|---|---|
| Code coverage | 100% cho từng loại Verilator hỗ trợ trên DUT | Báo cáo riêng line, branch/expression, toggle và FSM khi có điểm đo. Báo cáo thô và theo instance/cấu hình; dùng hợp điểm tương thích qua các run hợp lệ. |
| Functional và assertion | 100% bin và checkpoint áp dụng đã chốt | Đếm theo ID/configuration, yêu cầu checkpoint có hit và không có lỗi. |
| Requirement và mutation | 100% nghĩa vụ trong vplan và 100% mutant đại diện có thể phân biệt | Giữ kết quả của từng obligation, từng mutant và lý do nếu tương đương. |
| Regression | Toàn bộ testcase trong scope đạt | Số kết quả phải khớp số frame theo từng kênh sau khi trừ các frame bị reset hủy. |

Coverage chưa đạt được lập danh sách theo raw point ID và nguyên nhân. Exclusion cần bằng chứng và phê duyệt riêng trước khi tính số điều chỉnh. Chưa có exclusion. G5 cần kỹ sư xem coverage thô và coverage điều chỉnh, nếu có.

## 10. Quyết định phạm vi tại G0

- Dùng đặc tả 0.1 cho top `m_crc_engine` với đủ năm phương pháp. Phần test legacy ở §15.1 là lịch sử của luồng cũ.
- Đặt mục tiêu 100% từng metric code coverage mà Verilator đo được và 100% các bin chức năng đã duyệt. Hiển thị điểm chưa đạt trong kết quả thô.

## 11. Kiểm tra kế hoạch

`vlsit_verify_plan.py check vplan.csv --spec-index requirements.txt` báo `RESULT: PASS` cho 21 nghĩa vụ, 0 lỗi, 0 cảnh báo. Ma trận được tạo bằng `vlsit_verify_plan.py matrix vplan.csv`. Các testcase, mô hình, mô phỏng và code coverage đang ở trạng thái chưa chạy.
