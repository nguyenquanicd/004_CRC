# Verilator coverage

| Metric | Hit | Raw points | Coverage |
|---|---:|---:|---:|
| branch | 657 | 754 | 87.14% |
| expr | 683 | 739 | 92.42% |
| line | 473 | 492 | 96.14% |
| toggle | 24708 | 26202 | 94.30% |

Source-point union across elaborated specializations, retaining tool hierarchy names.

| Metric | Hit | Source points | Coverage |
|---|---:|---:|---:|
| branch | 112 | 118 | 94.92% |
| expr | 117 | 126 | 92.86% |
| line | 75 | 76 | 98.68% |
| toggle | 9607 | 10060 | 95.50% |

Verilator emitted no FSM points for the instrumented DUT.

Measured functional simulation bins **739/739**.

Functional scope is the measured C++ testcase catalog. Static obligations and human-approved closure are reported separately.

## Per configuration and instance

| Config | Instance | Metrics |
|---|---|---|
| M0 | TOP.m_crc_engine | toggle 66/66 (100.00%) |
| M0 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_0.u_crc_serial | branch 17/18 (94.44%) · expr 20/20 (100.00%) · line 10/10 (100.00%) · toggle 96/96 (100.00%) |
| M0 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 56/56 (100.00%) |
| M0 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M0 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 34/34 (100.00%) |
| M0R01 | TOP.m_crc_engine | toggle 66/66 (100.00%) |
| M0R01 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_0.u_crc_serial | branch 17/18 (94.44%) · expr 20/20 (100.00%) · line 10/10 (100.00%) · toggle 96/96 (100.00%) |
| M0R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 56/56 (100.00%) |
| M0R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M0R01 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 34/34 (100.00%) |
| M0R10 | TOP.m_crc_engine | toggle 66/66 (100.00%) |
| M0R10 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_0.u_crc_serial | branch 17/18 (94.44%) · expr 20/20 (100.00%) · line 10/10 (100.00%) · toggle 96/96 (100.00%) |
| M0R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 56/56 (100.00%) |
| M0R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M0R10 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 34/34 (100.00%) |
| M0R11 | TOP.m_crc_engine | toggle 66/66 (100.00%) |
| M0R11 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_0.u_crc_serial | branch 17/18 (94.44%) · expr 20/20 (100.00%) · line 10/10 (100.00%) · toggle 96/96 (100.00%) |
| M0R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 56/56 (100.00%) |
| M0R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M0R11 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 34/34 (100.00%) |
| M0W2 | TOP.m_crc_engine | toggle 42/42 (100.00%) |
| M0W2 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_0.u_crc_serial | branch 17/18 (94.44%) · expr 20/20 (100.00%) · line 10/10 (100.00%) · toggle 44/44 (100.00%) |
| M0W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 32/32 (100.00%) |
| M0W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 30/30 (100.00%) |
| M0W2 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 22/22 (100.00%) |
| M0W32 | TOP.m_crc_engine | toggle 162/162 (100.00%) |
| M0W32 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_0.u_crc_serial | branch 17/18 (94.44%) · expr 20/20 (100.00%) · line 10/10 (100.00%) · toggle 292/292 (100.00%) |
| M0W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 152/152 (100.00%) |
| M0W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 210/210 (100.00%) |
| M0W32 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 82/82 (100.00%) |
| M1 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M1 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_1.u_crc_initial_value | branch 24/26 (92.31%) · expr 20/20 (100.00%) · line 14/14 (100.00%) · toggle 262/262 (100.00%) |
| M1 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M1 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M1 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M1R01 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M1R01 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_1.u_crc_initial_value | branch 24/26 (92.31%) · expr 20/20 (100.00%) · line 14/14 (100.00%) · toggle 262/262 (100.00%) |
| M1R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M1R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M1R01 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M1R10 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M1R10 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_1.u_crc_initial_value | branch 24/26 (92.31%) · expr 20/20 (100.00%) · line 14/14 (100.00%) · toggle 262/262 (100.00%) |
| M1R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M1R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M1R10 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M1R11 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M1R11 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_1.u_crc_initial_value | branch 24/26 (92.31%) · expr 20/20 (100.00%) · line 14/14 (100.00%) · toggle 262/262 (100.00%) |
| M1R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M1R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M1R11 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M1W2 | TOP.m_crc_engine | toggle 70/70 (100.00%) |
| M1W2 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_1.u_crc_initial_value | branch 22/26 (84.62%) · expr 18/20 (90.00%) · line 13/14 (92.86%) · toggle 94/96 (97.92%) |
| M1W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 46/46 (100.00%) |
| M1W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 30/30 (100.00%) |
| M1W2 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 36/36 (100.00%) |
| M1W32 | TOP.m_crc_engine | toggle 1306/1306 (100.00%) |
| M1W32 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_1.u_crc_initial_value | branch 24/26 (92.31%) · expr 20/20 (100.00%) · line 14/14 (100.00%) · toggle 1478/1478 (100.00%) |
| M1W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 724/724 (100.00%) |
| M1W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 210/210 (100.00%) |
| M1W32 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 654/654 (100.00%) |
| M2 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M2 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 230/230 (100.00%) |
| M2 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M2 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M2 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M2R01 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M2R01 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 230/230 (100.00%) |
| M2R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M2R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M2R01 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M2R10 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M2R10 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 230/230 (100.00%) |
| M2R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M2R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M2R10 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M2R11 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M2R11 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 230/230 (100.00%) |
| M2R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M2R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M2R11 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M2W16D8 | TOP.m_crc_engine | toggle 126/126 (100.00%) |
| M2W16D8 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 186/186 (100.00%) |
| M2W16D8 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 102/102 (100.00%) |
| M2W16D8 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 114/114 (100.00%) |
| M2W16D8 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 64/64 (100.00%) |
| M2W2 | TOP.m_crc_engine | toggle 70/70 (100.00%) |
| M2W2 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 74/74 (100.00%) |
| M2W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 46/46 (100.00%) |
| M2W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 30/30 (100.00%) |
| M2W2 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 36/36 (100.00%) |
| M2W32 | TOP.m_crc_engine | toggle 1306/1306 (100.00%) |
| M2W32 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_2.u_crc_parallel | branch 18/20 (90.00%) · expr 17/17 (100.00%) · line 14/14 (100.00%) · toggle 1430/1430 (100.00%) |
| M2W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 724/724 (100.00%) |
| M2W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 210/210 (100.00%) |
| M2W32 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 654/654 (100.00%) |
| M3 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M3 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 272/314 (86.62%) |
| M3 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M3 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M3 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M3R01 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M3R01 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 272/314 (86.62%) |
| M3R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M3R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M3R01 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M3R10 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M3R10 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 278/314 (88.54%) |
| M3R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M3R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M3R10 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M3R11 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M3R11 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 278/314 (88.54%) |
| M3R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M3R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M3R11 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M3W2 | TOP.m_crc_engine | toggle 70/70 (100.00%) |
| M3W2 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 100/130 (76.92%) |
| M3W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 46/46 (100.00%) |
| M3W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 30/30 (100.00%) |
| M3W2 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 36/36 (100.00%) |
| M3W32 | TOP.m_crc_engine | toggle 1306/1306 (100.00%) |
| M3W32 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 1504/1556 (96.66%) |
| M3W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 724/724 (100.00%) |
| M3W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 210/210 (100.00%) |
| M3W32 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 654/654 (100.00%) |
| M3W3D24 | TOP.m_crc_engine | toggle 146/146 (100.00%) |
| M3W3D24 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 204/226 (90.27%) |
| M3W3D24 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 86/86 (100.00%) |
| M3W3D24 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 36/36 (100.00%) |
| M3W3D24 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 74/74 (100.00%) |
| M3W6D24 | TOP.m_crc_engine | toggle 158/158 (100.00%) |
| M3W6D24 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_3.u_crc_parallel_crcw | branch 20/22 (90.91%) · expr 17/17 (100.00%) · line 16/16 (100.00%) · toggle 226/250 (90.40%) |
| M3W6D24 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 98/98 (100.00%) |
| M3W6D24 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 54/54 (100.00%) |
| M3W6D24 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 80/80 (100.00%) |
| M4 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M4 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_4.u_crc_parallel_full | branch 22/30 (73.33%) · expr 26/35 (74.29%) · line 16/20 (80.00%) · toggle 299/474 (63.08%) |
| M4 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M4 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M4 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M4R01 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M4R01 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_4.u_crc_parallel_full | branch 22/30 (73.33%) · expr 26/35 (74.29%) · line 16/20 (80.00%) · toggle 304/474 (64.14%) |
| M4R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M4R01 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M4R01 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M4R10 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M4R10 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_4.u_crc_parallel_full | branch 22/30 (73.33%) · expr 26/35 (74.29%) · line 19/20 (95.00%) · toggle 303/474 (63.92%) |
| M4R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M4R10 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M4R10 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M4R11 | TOP.m_crc_engine | toggle 202/202 (100.00%) |
| M4R11 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_4.u_crc_parallel_full | branch 22/30 (73.33%) · expr 26/35 (74.29%) · line 19/20 (95.00%) · toggle 304/474 (64.14%) |
| M4R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 124/124 (100.00%) |
| M4R11 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 66/66 (100.00%) |
| M4R11 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 102/102 (100.00%) |
| M4W2 | TOP.m_crc_engine | toggle 70/70 (100.00%) |
| M4W2 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_4.u_crc_parallel_full | branch 22/30 (73.33%) · expr 26/35 (74.29%) · line 16/20 (80.00%) · toggle 96/198 (48.48%) |
| M4W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 46/46 (100.00%) |
| M4W2 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 30/30 (100.00%) |
| M4W2 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 36/36 (100.00%) |
| M4W32 | TOP.m_crc_engine | toggle 1306/1306 (100.00%) |
| M4W32 | TOP.m_crc_engine.gen_valid_config.u_crc_*.gen_method_4.u_crc_parallel_full | branch 22/30 (73.33%) · expr 26/35 (74.29%) · line 16/20 (80.00%) · toggle 1990/2410 (82.57%) |
| M4W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check | toggle 724/724 (100.00%) |
| M4W32 | TOP.m_crc_engine.gen_valid_config.u_crc_check.u_crc_check_compare | branch 2/2 (100.00%) · expr 9/9 (100.00%) · line 2/2 (100.00%) · toggle 210/210 (100.00%) |
| M4W32 | TOP.m_crc_engine.gen_valid_config.u_crc_gen | toggle 654/654 (100.00%) |

## Functional holes
