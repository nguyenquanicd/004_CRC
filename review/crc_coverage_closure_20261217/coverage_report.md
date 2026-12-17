# Báo cáo coverage thống nhất của CRC

| Hạng mục | Kết quả |
|---|---|
| Phạm vi | `m_crc_engine`, đặc tả 0.1, methods 0–4, 33 cấu hình trong catalog, Verilator 5.053 devel |
| Dữ liệu legacy | 142 database từ các lượt pass, gồm 114 lượt full regression và 28 lượt reset bổ sung. Bốn lượt đối chứng lỗi nằm ngoài tập coverage. Hash RTL và đặc tả khớp workspace hiện tại. |
| Functional coverage | 739/739 bin hit. Tập định danh gồm cấu hình, testcase và tên bin khớp báo cáo trước. |
| Phân tích điểm chưa hit | 1.666 điểm raw bất khả đạt trong các cấu hình tương ứng. Toàn bộ điểm có thể kích hoạt đã hit cho từng metric và từng method. |
| Coverage sau G5 | 100% từng metric Verilator có điểm đo ở cả 5 method. Nguyễn Quân duyệt 1.666 exclusion ngày 2026-12-17. Số raw được lưu trong bảng bên dưới. |
| Regression APB4 | Chạy mới và đạt 96/96 kết quả nhóm kiểm tra trong 24 tổ hợp. |

## Phương pháp tính coverage

- **Nguồn đo.** Verilator gộp 142 database từ các lượt pass trên 33 cấu hình legacy. Mỗi ID Verilator được tính một lần trong từng phạm vi. ID giữ thông tin metric, vị trí nguồn, instance và specialization. Một điểm hit khi bộ đếm của ít nhất một lượt hợp lệ lớn hơn 0. Gộp theo ID từ số điểm, rồi tính phần trăm cho từng metric.
- **Trước exclusion.** `100 × số điểm hit / tổng số điểm raw`.
- **Sau exclusion.** `100 × (số điểm hit − số điểm hit đã exclude) / (tổng số điểm raw − tổng số điểm đã exclude)`. Cả 1.666 điểm được duyệt đều chưa hit nên tử số giữ nguyên. Metric có 0 điểm đo được ghi N/A.
- **Functional coverage.** Tính theo số bin hit trên toàn bộ 739 bin trong catalog G0/G1, với khóa cấu hình, testcase và định danh bin. Kết quả là 739/739. Exclusion G5 áp dụng cho code coverage legacy. Regression APB4 có kết quả độc lập.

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

## Audit reachability và quyết định exclusion

- Với methods 0–4, các nhánh reflection được quyết định bởi `PARA_CRC_REF_IN` hoặc `PARA_CRC_REF_OUT` của cấu hình. Các cấu hình đối diện thực thi nhánh còn lại bằng ID raw riêng.
- Ở method 1 với bus một byte, chỉ số byte nạp bằng 0. Kết thúc byte sẽ đặt `w_payload_done`, nên nhánh kiểm tra byte kế tiếp và nhánh giảm chỉ số luôn bị chặn. [Method 1](../../rtl/m_crc_initial_value.sv)
- Ở method 3, đếm byte hợp lệ trong toàn bộ miền theo REQ-IF-004, gồm trạng thái reset, rồi duyệt mọi offset chunk cho từng cấu hình. Giới hạn bit từ phép duyệt được đối chiếu bằng một lượt duyệt độc lập các trạng thái idle, payload và augmentation. Cả 284 điểm toggle chưa hit của method 3 yêu cầu một bit có hai giá trị, trong khi bit đó chỉ có một giá trị ổn định trong cấu hình tương ứng. [Đặc tả 0.1](../../spec/CRC_Design_Specification.md) · [Method 3](../../rtl/m_crc_parallel_crcw.sv)
- Ở method 4 legacy, `PARA_SW_CFG=0` và hai wrapper buộc các cổng cấu hình software về 0. Độ rộng, polynomial, seed và reflection cho đường legacy được cố định lúc elaboration. Nhánh `START`, mã chọn độ rộng động và các toggle software thuộc phạm vi APB4. APB4 có kết quả riêng và các database đó không được đưa vào legacy. [Generator wrapper](../../rtl/m_crc_gen.sv) · [Checker wrapper](../../rtl/m_crc_check.sv) · [Method 4](../../rtl/m_crc_parallel_full.sv)

Audit khớp cả bốn tổng raw với kết quả gộp `verilator_coverage`. Nguyễn Quân duyệt tại G5 ngày 2026-12-17 cho đúng 1.666 điểm. Phạm vi phê duyệt gắn với hash RTL, danh sách điểm đã audit và catalog bin chức năng. Mỗi mục có ID tool, phạm vi cấu hình và lý do. [Quyết định G5](../../verification/sim/verilator_crc/docs/00_plan/signoff.md) · [Hồ sơ phê duyệt](../../verification/sim/verilator_crc/docs/91_coverage/g5_approval.json) · [Danh sách điểm và lý do](evidence/legacy_g5_uncovered.json)

Coverage thay thế đã chạy các cấu hình reflection tương ứng, cấu hình nhiều byte của method 1, các độ dài hợp lệ theo REQ-IF-004 ở method 3 và đường software method 4 trong APB4.

## Regression APB4 mới

Bốn nhóm kiểm tra gồm hợp đồng thanh ghi, profile CRC, DMA transfer dài và CDC/IRQ/reset. Sáu tổ hợp FIFO depth 2, 16, 1024 với hai chiều tỷ lệ clock chạy cùng mô hình cell synthesis và ba seed metastability `1`, `19`, `97`, đạt **96/96**. Hash các input của campaign mới đã được đối chiếu với workspace. Bộ kiểm tra bằng chứng R-034 vẫn báo thiếu tổng kết mức kích hoạt assertion của R-025. [Kết quả APB4](evidence/apb4_regression_results.json)

## Các file liên quan

| File | Mục đích |
|---|---|
| [verification_report.md](../../verification/sim/verilator_crc/docs/verification_report.md) | Tổng hợp xác minh và bằng chứng baseline gốc |
| [coverage_final/report.md](evidence/legacy_raw_report.md) | Kết quả raw của RTL được audit, gồm bảng theo instance và cấu hình |
| [coverage_g5/summary.json](evidence/legacy_g5_summary.json) | Số raw, exclusion và kết quả sau G5 theo từng method và từng metric |
| [coverage_g5/uncovered.json](evidence/legacy_g5_uncovered.json) | Danh sách ID của các điểm bất khả đạt và lý do theo từng cấu hình |
| [coverage_g5/functional_bins.json](evidence/legacy_functional_bins.json) | 739 bin chức năng và trạng thái hit của từng bin |
| [Kết quả regression legacy](evidence/legacy_regression_results.json) | 114 lượt chính, 28 lượt reset bổ sung và 4 đối chứng lỗi, kèm cấu hình, seed và hash artifact |
| [signoff.md](../../verification/sim/verilator_crc/docs/00_plan/signoff.md) và [g5_approval.json](../../verification/sim/verilator_crc/docs/91_coverage/g5_approval.json) | Quyết định của Nguyễn Quân và phạm vi exclusion có thể kiểm bằng hash |
| [Kết quả APB4](evidence/apb4_regression_results.json) | Kết quả regression APB4, gồm đường CRC cấu hình bằng software |
| [crc_legacy_reachability.py](../../verification/sim/verilator_crc/scripts/crc_legacy_reachability.py) | Tái lập tính toán và kiểm ràng buộc của G5 trước khi áp dụng exclusion |

## Tái lập

Báo cáo và các file trong `evidence/` lưu số liệu tổng hợp theo Git. Các database, vector, log và binary đầy đủ nằm trong thư mục `runs/` của chiến dịch gốc. Regression APB4 cần checkout `004_CRC` cùng các thư viện anh em được liệt kê trong [filelist](../../rtl/filelist_apb4.f).

Chạy từ thư mục `004_CRC`. Lệnh coverage kiểm hash các database legacy đã lưu và đối chiếu quyết định G5 trước khi áp dụng exclusion. Tham số đầu tiên là thư mục output mới. Lệnh APB4 tạo campaign mới.

```powershell
Push-Location verification/sim/verilator_crc
python scripts/crc_legacy_reachability.py runs/legacy_g5_replay runs/20261216T204355.142118Z runs/20261216T205148.124453Z --approval docs/91_coverage/g5_approval.json
Pop-Location
python verification/crc_apb4/run_apb4.py --cdc-matrix
```
