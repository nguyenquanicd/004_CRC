# CRC verification review

| Gate | Status | Approver | Date | Evidence |
|---|---|---|---|---|
| G0 | Approved in chat | Nguyễn Quân | 2026-12-16 | [Plan](verification_plan.md), [vplan](vplan.csv) |
| G1 | Approved in chat | Nguyễn Quân | 2026-12-16 | [Design verification specification](dv_spec.md), C++ harness and Python vectors |
| G3 | Pending | | | Model and coverage contract review |
| G5 | Pending | | | [Coverage và audit](../verification_report.md). Không tính exclusion. |
| G6 | Pending | | | Final verification report |

G0 decision received in chat on 2026-12-16

> Chọn A, duyệt G0. Dùng đặc tả 0.1 cho top m_crc_engine, chạy đủ 5 phương pháp bằng Verilator và đạt 100% từng metric code coverage đo được cùng các bin chức năng đã duyệt.

G1 decision received in chat on 2026-12-16

> Chọn C++ + Python, duyệt G1. Người duyệt: Nguyễn Quân. Chọn vì dễ replay cùng vector và seed trên cả 5 phương pháp. Triển khai và chạy Verilator đến khi đạt 100% từng metric code coverage đo được và các bin chức năng đã duyệt.
