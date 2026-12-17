# Exclusion coverage CRC legacy đã duyệt tại G5

> Bản lưu trước khi hợp nhất. Xem [coverage_report.md](../../../../../review/crc_coverage_closure_20261217/coverage_report.md) để dùng báo cáo hiện hành.

Nguyễn Quân duyệt ngày 2026-12-17 đúng **1.666 điểm raw bất khả đạt** của `m_crc_engine` methods 0–4 trong 33 cấu hình đã audit. Phạm vi phê duyệt kết thúc khi hash RTL, danh sách điểm audit hoặc catalog bin chức năng thay đổi. [Quyết định trong chat](../00_plan/signoff.md) · [Hồ sơ JSON](g5_approval.json)

| Metric | Điểm đã duyệt | Phạm vi và căn cứ kỹ thuật |
|---|---:|---|
| Line | 19 | Nhánh qua byte kế tiếp của cấu hình một byte ở method 1 và các block reflection hoặc START đã tắt trong cấu hình method 4 tương ứng. |
| Branch | 97 | Các nhánh reflection cố định theo tham số, nhánh byte kế tiếp ở cấu hình một byte, và đường cấu hình động đã tắt ở method 4 legacy. |
| Expression | 56 | Điều kiện byte kế tiếp ở cấu hình một byte và biểu thức cấu hình software có giá trị cố định ở method 4 legacy. |
| Toggle | 1.494 | Chỉ số byte ở method 1 có một lane, bit bất biến trong miền legal của method 3 theo REQ-IF-004, và các bit cấu hình buộc hằng ở method 4 legacy. |

Danh sách điểm ghi file, dòng, metric, chiều toggle hoặc nhãn điểm, hierarchy và lý do theo từng cấu hình. Coverage thay thế dùng các specialization có reflection tương ứng, các cấu hình nhiều byte, các độ dài hợp lệ của method 3 và regression APB4 cho đường software method 4. Kết quả APB4 thuộc campaign riêng. [Danh sách đã audit](../../runs/20261216T204355.142118Z/coverage_g5/uncovered.json) · [Báo cáo số raw và sau exclusion](../../../../../review/crc_coverage_closure_20261217/coverage_audit.md)
