# Báo cáo xác minh 004_CRC bằng Verilator

Nguyễn Quân đã duyệt G5 cho RTL hiện tại. Sau 1.666 exclusion, mỗi metric Verilator có điểm đo đạt 100% ở cả 5 method legacy. Functional coverage đạt 739/739. Các bảng bên dưới lưu kết quả của baseline gốc. [Coverage report thống nhất: cách tính, raw, sau G5 và các file bằng chứng](../../../../review/crc_coverage_closure_20261217/coverage_report.md)

| Hạng mục | Kết quả |
|---|---|
| Phạm vi | Block `m_crc_engine`, đặc tả 0.1, methods 0–4, 33 cấu hình |
| Verilator | 5.053 devel, `v5.052-352-gc265bd444` |
| Mô phỏng | 140/140 lượt pass, không tính 4 đối chứng lỗi và cold replay |
| Functional coverage | 739/739 bin mô phỏng đã hit |
| Code coverage thô | Chưa đạt 100% từng metric, không áp dụng exclusion |
| Rule check | 13 lỗi và 1 cảnh báo, REQ-RTL-001 fail |
| Review | G0 và G1 do Nguyễn Quân duyệt. G3, G5 và G6 chờ quyết định. |

## Regression và bằng chứng

| Testcase | Phạm vi/chức năng | Kết quả | Review |
|---|---|---|---|
| `t_crc_duplex` | Đối chiếu năm method, CRC, match/mismatch, latency, frame/mask, stalled final, giữ output và tiến triển theo cả hai hướng | 15/15 pass | Pending |
| `t_crc_options` | Bốn tổ hợp reflection, init/XOR, boundary width, prefix đầy đủ ở mỗi configuration có test, chunk không chia byte | 82/82 pass | Pending |
| `t_crc_reset` | Idle, active, pending cả hai hướng và kết quả đầu sau reset | 43/43 pass | Pending |
| `t_crc_static` | Cấu trúc và lint mỗi selector, 21 tổ hợp tham số bất hợp lệ | 26/26 check pass, rule checker fail | Pending |
| Qualification | 6 known-answer CRC. Bốn lỗi giả lập tại snapshot quan sát gồm sai CRC, sai compare, đổi kết quả lúc stall và mất valid | 6/6 đáp án đúng, 4/4 lỗi bị phát hiện | Pending |

[Kết quả base](../runs/20261216T134711.461187Z/results.json) · [Reset extension](../runs/20261216T134711.461187Z/reset_extension/results.json) · [Chunk lẻ](../runs/20261216T135216.126738Z/results.json) · [Static](../runs/20261216T134711.461187Z/static/results.json)

## Code coverage

Mỗi điểm có ít nhất một hit được tính một lần. Cột raw giữ nguyên định danh của Verilator, bao gồm các specialization tham số. Cột điểm nguồn gộp các specialization bằng cùng file, dòng, cột, loại, nhãn và hierarchy. Các dòng thống kê giữ nguyên điểm chưa hit trong mẫu số.

| Metric | Raw Verilator | Gộp theo điểm nguồn | Raw points bất khả đạt qua audit |
|---|---:|---:|---:|
| Line | 419/432 (96,99%) | 58/58 (100%) | 13 |
| Branch | 687/748 (91,84%) | 108/108 (100%) | 61 |
| Expression | 706/708 (99,72%) | 74/74 (100%) | 2 |
| Toggle | 24.756/25.042 (98,86%) | 9.400/9.436 (99,62%) | 286 |
| FSM | 0 điểm instrumented | 0 điểm instrumented | 0 |

[Raw và theo instance/configuration](../runs/20261216T134711.461187Z/coverage_final/report.md) · [Audit từng điểm thiếu](../runs/20261216T134711.461187Z/coverage_final/uncovered_audit.json) · [739 bin](../runs/20261216T134711.461187Z/coverage_final/functional_bins.json)

Baseline có 42 toggle chưa hit sau gộp điểm nguồn. Reset supplement hit bốn điểm cao-xuống-thấp của thanh ghi keep. Configuration M3W3D24 hit thêm hai điểm ở bit thấp của chunk index. **36 toggle còn lại sau khi gộp theo điểm nguồn** nằm trong method 3. Các điểm này thuộc bit hằng do giới hạn word và phép tính địa chỉ, ví dụ `w_valid_bit_cnt[2:0]` luôn bằng 0 vì được tính bằng số byte nhân 8 (`rtl/m_crc_parallel_crcw.sv:148`). Phần còn lại của raw gồm các nhánh reflection cố định theo tham số, nhánh byte kế tiếp ở specialization một byte, và toggle địa chỉ/counter có miền cố định. Audit liệt kê cấu hình và lý do riêng từng điểm. Tính theo tập điểm được audit là có thể kích hoạt, số hit khớp mẫu số cho cả bốn metric. Kết luận chính thức vẫn dùng raw vì chưa có exclusion được kỹ sư duyệt.

Tool gộp một số leaf thành tên hierarchy có wildcard `u_crc_*` trong raw database. Báo cáo theo configuration và theo chính định danh instance của tool. Số điểm của hai leaf này không thể tách từ database đã tạo.

## Waveform và replay

| Mục | Waveform | Nội dung | Review |
|---|---|---|---|
| WF-001 | [M2R11](../runs/20261216T134711.461187Z/M2R11/t_crc_reset/20261025/trace.vcd) | Reset abort và pending result | Pending |
| WF-002 | [M0](../runs/20261216T134711.461187Z/M0/t_crc_duplex/20261025/trace.vcd) | Serial bits và augmentation | Pending |
| WF-003 | [M1](../runs/20261216T134711.461187Z/M1/t_crc_duplex/20261025/trace.vcd) | Serial word | Pending |
| WF-004 | [M2](../runs/20261216T134711.461187Z/M2/t_crc_duplex/20261025/trace.vcd) | Parallel và prefix | Pending |
| WF-005 | [M3](../runs/20261216T134711.461187Z/M3/t_crc_duplex/20261025/trace.vcd) | Chunked | Pending |
| WF-006 | [M4R11](../runs/20261216T134711.461187Z/M4R11/t_crc_options/20261025/trace.vcd) | Reflection và XOR | Pending |
| WF-007 | [M2R01](../runs/20261216T134711.461187Z/M2R01/t_crc_options/20261025/trace.vcd) | Generator result giữ khi stall | Pending |
| WF-008 | [M4](../runs/20261216T134711.461187Z/M4/t_crc_duplex/20261025/trace.vcd) | Checker match | Pending |
| WF-009 | [M2R10](../runs/20261216T134711.461187Z/M2R10/t_crc_options/20261025/trace.vcd) | Checker mismatch/stall | Pending |
| WF-010 | [M1R11](../runs/20261216T134711.461187Z/M1R11/t_crc_options/20261025/trace.vcd) | Hai kênh tiến triển độc lập | Pending |

Đã ghi 39 VCD bao gồm ca replay, khoảng 3,71 MB. Đã kiểm tra header, cổng chính và SHA-256 của từng file. Cold replay build sạch M2, seed 20261025 cho `t_crc_duplex` cho vector, VCD và raw coverage giống nhau theo SHA-256. Đã kiểm tra hash cho 3 snapshots và 615 artifact per-case. [Waveform ledger](waveform_review.csv) · [Cold replay](../runs/20261216T134711.461187Z/cold_replay_receipt.json) · [Integrity](../runs/20261216T134711.461187Z/integrity_check.json)

Giữ pilot lỗi build, kết quả pass, đối chứng lỗi, các log công cụ và thời gian/đĩa. Peak RAM chưa đo. Cold replay mới bao phủ một testcase và seed, chưa có full campaign replay hoặc schema v2 package/closure verdict.

## Bugs và quyết định

[BUG-001–003](bug_report.md) tổng hợp 13 lỗi và một cảnh báo của rule checker. Kết quả Verilator lint và hierarchy đều pass trên năm selector. Source RTL giữ nguyên. [Log rule checker](../runs/20261216T134711.461187Z/static/rules.log)

Chưa có phê duyệt exclusion, waiver, thay đổi Verification IP hoặc protocol deviation. Đối chứng lỗi thay snapshot C++ ở biên quan sát. Chưa chạy formal, gate-level/STA hoặc đo X propagation. Chưa xuất counter non-vacuity chi tiết cho từng property theo closure schema của skill.

## Đối chiếu quy tắc

| Rule | Status | Evidence hoặc giới hạn |
|---|---|---|
| R-100 | passed | Báo cáo phân biệt kết quả đo, kiểm tra cấu trúc và phê duyệt của kỹ sư. |
| R-101 | passed | Giữ nguyên RTL và collateral legacy. |
| R-102 | passed | Đã đọc block rule slice. |
| R-103 | passed | Oracle từ đặc tả 0.1 và G0. |
| R-104 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-105 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-106 | passed | G0 đã duyệt trước khi có mã test. |
| R-107 | passed | 21/21 nghĩa vụ có trace và vplan qua kiểm tra. |
| R-108 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-109 | passed | Seed, thời hạn và lệnh lưu trong mỗi run. |
| R-110 | passed | Filelist thiết kế tách biệt testbench. |
| R-111 | passed | Phiên bản và cờ công cụ lưu trong run. |
| R-112 | manual | Từng process có resource record và receipt. Skill evidence schema chưa xác nhận. |
| R-113 | manual | G0/G1 đã duyệt, G3/G5/G6 chưa duyệt. |
| R-114 | manual | Các trạng thái dưới đây dựa trên artifact hiện có; manual yêu cầu review. |
| R-115 | passed | Zero waiver. |
| R-116 | passed | Rerun cho ca reset và chunk lẻ giữ baseline. |
| R-117 | passed | Tài liệu và harness ghi nguồn do AI soạn. |
| R-118 | manual | Provenance ghi trong tài liệu; structured skill evidence manifest chưa hoàn tất. |
| R-119 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-120 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-121 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-122 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-123 | passed | Drive clock thấp, sample trước và sau cạnh lên. |
| R-124 | passed | Snapshot monitor đọc cổng thụ động. |
| R-125 | passed | Python polynomial division, sáu known-answer và đối chứng lỗi. |
| R-126 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-127 | passed | Watchdog trong C++ và timeout subprocess. |
| R-128 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-129 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-140 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-141 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-142 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-143 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-144 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-145 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-146 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-147 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-148 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-149 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-160 | passed | 21 nghĩa vụ block theo specification. |
| R-161 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-162 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-163 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-164 | passed | Predictor CRC đã được chạy trên mọi method. |
| R-165 | passed | So CRC, decision, latency, stall, framing và reset. |
| R-166 | manual | Functional 739/739; per-property assertion telemetry thiếu. |
| R-167 | manual | Đã kiểm tra latency mô phỏng; formal/performance vật lý chưa chạy. |
| R-168 | passed | 111 regression run và 29 run bổ sung, static được triage. |
| R-169 | manual | Sign-off chưa duyệt. |
| R-250 | passed | Duplex và reset kết hợp nhiều chức năng. |
| R-251 | passed | RNG seed xác định, mọi payload dùng mask hợp lệ. |
| R-252 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-253 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-254 | passed | Không có VIP hợp lệ trong phạm vi kiểm tra. |
| R-255 | passed | Giao thức nội bộ theo spec, không có bus deviation. |
| R-256 | passed | BFM cục bộ, không phát hành hoặc thay VIP. |
| R-257 | passed | Bảng điểm thiếu và lý do không thể kích hoạt tại audit. |
| R-258 | passed | Không force RTL. |
| R-259 | passed | Báo cáo xác minh hợp nhất. |
| R-200 | manual | Đã duyệt mục tiêu; formal closure contract schema v2 chưa tạo. |
| R-201 | manual | Đã đo code, functional và đối chứng; assertion schema còn thiếu. |
| R-202 | passed | Hash kiểm tra trước merge, tool merge đối chiếu với union hit. |
| R-203 | manual | Chưa xuất bộ đếm theo schema non-vacuity cho từng property. |
| R-204 | manual | 4/4 observation mutations, không phải campaign mutation RTL đầy đủ. |
| R-205 | passed | Zero exclusion được tính vào coverage. |
| R-206 | passed | Raw từng loại và source-point union báo riêng. |
| R-207 | manual | Đã công bố raw coverage; G5 chưa duyệt. |
| R-208 | manual | Có raw theo tool instance và audit toàn bộ điểm; review kỹ sư còn chờ. |
| R-215 | passed | Catalog cấu hình, testcase và seed do runner ghi. |
| R-216 | passed | Cold replay có kiểm tra cho một khóa test/config/seed. |
| R-217 | passed | Smoke, nightly và full có cấu hình và timeout. |
| R-218 | passed | Static findings có phân loại và run log. |
| R-219 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-220 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-221 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-222 | manual | REQ-RTL-001 fail, còn vấn đề cần duyệt. |
| R-230 | passed | Không có AI sign-off. |
| R-231 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-232 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-233 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-234 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-235 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-236 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-237 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-238 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-239 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-240 | passed | Phương pháp phân bổ theo nghĩa vụ trong vplan. |
| R-241 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-242 | passed | Failure-mode list tại plan. |
| R-243 | manual | Rule findings được triage, không thay expected để né lỗi. |
| R-244 | manual | Đang chờ review độc lập theo từng hàng testcase. |
| R-245 | passed | Plan narrative và vplan. |
| R-246 | passed | Matrix lưu trong plan và phạm vi testcase trong báo cáo. |
| R-247 | passed | Interaction của combined tests ghi trong vplan. |
| R-248 | manual | As-built và G1 có record; khác biệt thực thi được mô tả. |
| R-249 | passed | Người dùng chọn C++ + Python và ghi lý do. |
| R-260 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-261 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-262 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-263 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-264 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-265 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-266 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-267 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-268 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-269 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-270 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-271 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-272 | manual | Giữ workspace và snapshot; schema 2 package checker chưa chạy. |
| R-273 | manual | Lệnh/seed/tool cung cấp trong evidence; schema 2 package chưa xác nhận. |
| R-274 | manual | Một cold replay so hash đã thực hiện bằng runner cục bộ. |
| R-275 | manual | Chưa có review retention theo schema 2. |
| R-276 | passed | Runner sinh vector từ tham số và seed, giữ inputs và output. |
| R-277 | passed | Một job, giới hạn dung lượng và nhật ký tài nguyên. |
| R-278 | passed | Trace giới hạn 2048 cycle và độ sâu 1. |
| R-279 | manual | Đã đo wall-clock và disk; peak RAM chưa đo. |
| R-280 | passed | Giữ cả pilot fail và passing runs. |
| R-281 | manual | Header dùng chung trong C++ harness; chưa có từng source testcase riêng. |
| R-282 | passed | 4 đối chứng phát hiện lỗi, evidence per case. |
| R-283 | passed | 39 waveforms, có mapping theo risk. |
| R-284 | manual | Chờ kỹ sư review source/result/waveform. |
| R-285 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-286 | passed | Checkpoint và tiêu chí tại plan, C++ source header. |
| R-287 | manual | Ba testcase trong harness dùng chung; chưa tách test layer theo từng file test. |
| R-290 | passed | Bản as-built có provenance và references. |
| R-291 | passed | Phân bổ phương pháp và mục tiêu. |
| R-292 | manual | Bản G1 có diagram, as-built ghi chú ánh xạ implementation. |
| R-293 | passed | Ví dụ chạy, template và checklist. |
| R-294 | not run | Chưa có xác nhận riêng tại phạm vi chạy này. |
| R-295 | passed | As-built check PASS; kết quả từ run records. |
| R-296 | manual | Draw.io giữ kiến trúc G1; diagram của các nội bộ C++ chưa hoàn chỉnh. |
| R-297 | manual | Có một design verification spec as-built cùng vplan, bug report và báo cáo. |
| R-298 | passed | Signal-level interface theo đặc tả. |
| R-299 | passed | Build native từ filelist retained. |
| R-300 | passed | Seed xác định, checks in-run và replay. |
| R-301 | manual | C++ boundary check, chưa có SV bind hoặc non-vacuity export theo property. |
| R-302 | passed | Ghép theo channel order và drain. |
| R-303 | passed | Mục tiêu, raw/source point merge và policy. |
| R-304 | passed | Có smoke/nightly/full và lý do loại các branch phụ. |
| R-305 | passed | 20 passing, 1 failing trong trace. |
| R-310 | passed | Một bug report. |
| R-311 | passed | Reproduce, expected, root cause và bằng chứng từng nhóm. |
| R-312 | passed | Mọi bug để Pending. |
