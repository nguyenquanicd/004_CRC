# 004_CRC Verilator verification

## Tiếng Việt

Chạy từ thư mục này với Python 3.8+, G++ hỗ trợ C++20 và Verilator. Trên Windows, có thể đặt biến `OSS_CAD_SUITE` tới bản cài đã dùng cho campaign hoặc đưa công cụ lên `PATH`. Runner chọn `verilator_bin.exe` và `verilator_coverage_bin.exe` của OSS CAD Suite khi đã cấu hình. `CXX` có thể chọn G++ khác. Không cần UVM.

```powershell
python scripts/run_crc.py --config M2 --trace
python scripts/run_crc.py --tier full --trace
python scripts/crc_static.py $campaign --rule-checker $env:VLSIT_RTL_RULE_CHECKER
python scripts/crc_coverage.py $campaign
python scripts/crc_reset_extension.py $campaign
python scripts/crc_coverage.py $campaign
```

Đặt `$campaign` bằng đường dẫn in ở đầu lệnh build/run. Để chạy lại một testcase cụ thể, ví dụ `python scripts/run_crc.py --config M1R11 --case t_crc_reset --seed 20261025 --trace`. Baseline với hash nguồn nằm trong `snapshots/`. Giữ nguyên cả `runs/` và `snapshots/` khi bàn giao dữ liệu. Hai thư mục này bị git ignore vì có executable và artifact lớn.

Mô hình Python tính phần dư đa thức. Harness C++ lấy mẫu cổng trước và sau cạnh lên và kiểm tra CRC, latency, reset, stall và progress. Test fault qualification thay đổi có chủ đích snapshot trong C++ checker, không ghi thanh ghi RTL nội bộ. Chỉ run pass đúng seed/cấu hình được dùng để tính coverage. Dữ liệu raw, source-point union, điểm chưa đạt và tính theo nhóm instance mà Verilator gắn được xuất riêng. Không có exclusion tự động.

## English

Run the commands above from the simulation root with Python, G++ and the Verilator toolchain. Use the printed run path for `$campaign`. `--config`, `--case`, `--seed` and `--trace` select a deterministic replay. The reset extension reuses the executable from that campaign and retains its SHA-256. Preserve raw database files and execution logs when archiving.

The standalone simulation workspace stores configuration and compile flags in each campaign. Clock/reset, signal vectors, tool invocations, reference answers, raw coverage and first-window VCDs remain available for review. See [design verification specification](docs/00_plan/dv_spec.md) and [verification plan](docs/00_plan/verification_plan.md).
