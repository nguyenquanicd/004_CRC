# Audit coverage CRC legacy và regression APB4

> Bản lưu trước khi hợp nhất. Xem [coverage_report.md](coverage_report.md) để dùng báo cáo hiện hành.

| Hạng mục | Kết quả |
|---|---|
| Phạm vi | `m_crc_engine`, đặc tả 0.1, methods 0–4, 33 cấu hình trong catalog, Verilator 5.053 devel |
| Dữ liệu legacy | 142 database từ các lượt pass, gồm 114 lượt full regression và 28 lượt reset bổ sung. Bốn lượt đối chứng lỗi nằm ngoài tập coverage. Hash RTL và đặc tả khớp workspace hiện tại. |
| Functional coverage | 739/739 bin hit. Tập định danh gồm cấu hình, testcase và tên bin khớp báo cáo trước. |
| Phân tích điểm chưa hit | 1.666 điểm raw bất khả đạt trong các cấu hình tương ứng. Toàn bộ điểm có thể kích hoạt đã hit cho từng metric và từng method. |
| Coverage sau G5 | 100% từng metric Verilator có điểm đo ở cả 5 method. Nguyễn Quân duyệt 1.666 exclusion ngày 2026-12-17. Số raw được lưu trong bảng bên dưới. |
| Regression APB4 | Chạy mới và đạt 96/96 kết quả nhóm kiểm tra trong 24 tổ hợp. |

Báo cáo do Codex soạn từ database Verilator và logic reachability gắn với hash của RTL được audit. [Coverage raw và từng instance](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/coverage_final/report.md) · [Kết quả sau G5](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/coverage_g5/summary.json) · [Lý do theo từng điểm và từng cấu hình](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/coverage_g5/uncovered.json) · [739 bin và verdict](../../verification/sim/verilator_crc/runs/20261216T204355.142118Z/coverage_g5/functional_bins.json) · [Hồ sơ exclusion](../../verification/sim/verilator_crc/docs/91_coverage/exclusions.md)

## Coverage theo method

Mỗi ô ghi `hit/raw → hit/sau G5`. Mẫu số sau G5 bằng mẫu số raw trừ các điểm đã được duyệt exclusion. Verilator ghi nhận 0 điểm FSM trong cả năm method.

| Method | Line | Branch | Expression | Toggle | Exclusion |
|---|---:|---:|---:|---:|---:|
| 0 | 56/56 → 56/56 | 91/96 → 91/91 | 127/127 → 127/127 | 1.740/1.740 → 1.740/1.740 | 5 |
| 1 | 89/90 → 89/89 | 148/162 → 148/148 | 145/147 → 145/145 | 6.596/6.598 → 6.596/6.596 | 19 |
| 2 | 106/106 → 106/106 | 134/148 → 134/134 | 155/155 → 155/155 | 6.866/6.866 → 6.866/6.866 | 14 |
| 3 | 138/138 → 138/138 | 170/186 → 170/170 | 181/181 → 181/181 | 7.538/7.822 → 7.538/7.538 | 300 |
| 4 | 108/126 → 108/108 | 138/186 → 138/138 | 183/237 → 183/183 | 7.272/8.480 → 7.272/7.272 | 1.328 |

| Metric gộp theo ID Verilator | Raw | Exclusion | Sau G5 |
|---|---:|---:|---:|
| Line | 473/492 (96,14%) | 19 | 473/473 (100%) |
| Branch | 657/754 (87,14%) | 97 | 657/657 (100%) |
| Expression | 683/739 (92,42%) | 56 | 683/683 (100%) |
| Toggle | 24.708/26.202 (94,30%) | 1.494 | 24.708/24.708 (100%) |

## Cơ sở reachability

- Với methods 0–4, các nhánh reflection được quyết định bởi `PARA_CRC_REF_IN` hoặc `PARA_CRC_REF_OUT` của cấu hình. Các cấu hình đối diện thực thi nhánh còn lại bằng ID raw riêng.
- Ở method 1 với bus một byte, chỉ số byte nạp bằng 0. Kết thúc byte sẽ đặt `w_payload_done`, nên nhánh kiểm tra byte kế tiếp và nhánh giảm chỉ số luôn bị chặn. [Method 1](../../rtl/m_crc_initial_value.sv)
- Ở method 3, đếm byte hợp lệ trong toàn bộ miền theo REQ-IF-004, gồm trạng thái reset, rồi duyệt mọi offset chunk cho từng cấu hình. Giới hạn bit từ phép duyệt được đối chiếu bằng một lượt duyệt độc lập các trạng thái idle, payload và augmentation. Cả 284 điểm toggle chưa hit của method 3 yêu cầu một bit có hai giá trị, trong khi bit đó chỉ có một giá trị ổn định trong cấu hình tương ứng. [Đặc tả 0.1](../../spec/CRC_Design_Specification.md) · [Method 3](../../rtl/m_crc_parallel_crcw.sv)
- Ở method 4 legacy, `PARA_SW_CFG=0` và hai wrapper buộc các cổng cấu hình software về 0. Độ rộng, polynomial, seed và reflection cho đường legacy được cố định lúc elaboration. Nhánh `START`, mã chọn độ rộng động và các toggle software thuộc phạm vi APB4. APB4 có kết quả riêng và các database đó không được đưa vào legacy. [Generator wrapper](../../rtl/m_crc_gen.sv) · [Checker wrapper](../../rtl/m_crc_check.sv) · [Method 4](../../rtl/m_crc_parallel_full.sv)

Audit khớp cả bốn tổng raw với kết quả gộp `verilator_coverage`. Phê duyệt G5 theo R-205 và R-208 áp dụng cho đúng hash RTL, tập điểm đã audit và catalog bin trong hồ sơ. Tập điểm chưa có lý do còn 0. Việc áp dụng exclusion chỉ thay đổi mẫu số trong kết quả coverage sau xử lý.

## Regression APB4 mới

Bốn nhóm kiểm tra gồm hợp đồng thanh ghi, profile CRC, DMA transfer dài và CDC/IRQ/reset. Sáu tổ hợp FIFO depth 2, 16, 1024 với hai chiều tỷ lệ clock chạy cùng mô hình cell synthesis và ba seed metastability `1`, `19`, `97`, đạt **96/96**. Hash các input của campaign mới đã được đối chiếu với workspace. Bộ kiểm tra bằng chứng R-034 vẫn báo thiếu tổng kết mức kích hoạt assertion của R-025. [Kết quả APB4](../../verification/crc_apb4/runs/20261216T205917.366911Z/results.json)

## Tái lập

Chạy từ thư mục `004_CRC`. Lệnh coverage kiểm hash các database legacy đã lưu và đối chiếu quyết định G5 trước khi áp dụng exclusion. Tham số đầu tiên là thư mục output mới. Lệnh APB4 tạo campaign mới.

```powershell
Push-Location verification/sim/verilator_crc
python scripts/crc_legacy_reachability.py runs/legacy_g5_replay runs/20261216T204355.142118Z runs/20261216T205148.124453Z --approval docs/91_coverage/g5_approval.json
Pop-Location
python verification/crc_apb4/run_apb4.py --cdc-matrix
```
