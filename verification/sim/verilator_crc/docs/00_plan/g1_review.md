# G1 review checklist

Bản `dv_spec.md` mô tả phương án C++ đề xuất. Người duyệt ghi tên, vai trò, phương án và lý do. Đánh dấu Yes, No hoặc N/A cùng phạm vi nếu cần.

- [ ] Mục 1–2 — Feature, oracle, phạm vi và mục tiêu reuse phù hợp?
- [ ] Mục 3 — Phương án đã chọn và lý do đã ghi đúng?
- [ ] Mục 4–5 — Sơ đồ, wrapper, cổng, clock/reset và giới hạn từng component rõ ràng?
- [ ] Mục 4.7, 6 — Build/replay có gói độc lập, tier, budget và hạch toán coverage theo từng metric?
- [ ] Mục 7 — Test mới dùng lại scenario và khai báo đủ checkpoint, seed và waveform?
- [ ] Mục 8 — Oracle độc lập, biết giới hạn, có qualification và pass rule bắt gap?
- [ ] Mục 8.8–8.9 — Assertion có non-vacuity và scoreboard có kiểm tra drain cuối test?
- [ ] Mục 9–12 — Trạng thái not run và các thiếu hụt ghi đúng thực tế?
- [ ] Mục 2.6 — Truy vết vplan liên kết đủ yêu cầu, testcase, check và bin?
