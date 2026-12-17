# RTL rule check

Files: m_crc_check.sv, m_crc_engine.sv, m_crc_gen.sv, m_crc_initial_value.sv, m_crc_parallel.sv, m_crc_parallel_crcw.sv, m_crc_parallel_full.sv, m_crc_serial.sv

| Level | Rule | File:line | Finding |
|---|---|---|---|
| ERROR | ARI-05 | m_crc_engine.sv:81 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_engine.sv:93 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_engine.sv:96 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_initial_value.sv:52 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel.sv:51 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel_crcw.sv:58 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel_crcw.sv:161 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel_full.sv:51 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | COM-13 | m_crc_initial_value.sv:173 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 170): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_parallel.sv:168 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 165): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_parallel_crcw.sv:195 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 192): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_parallel_full.sv:184 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 181): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_serial.sv:128 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 124): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| WARN | HIE-02 | m_crc_check.sv:10 | module has instances and also logic; a structural top should contain instances only (HIE-02) |

Rules failed: ARI-05, COM-13
Rules warned: HIE-02
Rules clean: ARI-04, CMT-01, CMT-05, COM-02, COM-03, COM-04, COM-06, COM-07, COM-09, COM-10, COM-11, COM-12, ENM-01, ENM-03, ENM-04, ENM-05, ENM-06, FIL-01, FIL-02, FIL-03, FIL-04, FIL-05, FIL-06, HIE-01, HIE-03, HIE-05, NAM-07, NAM-08, NAM-09, NAM-TBL, P1, P11, P12, P13, P14, P17, P18, P19, P2, P20, P21, P22, P24, P25, P26, P27, P29, P3, P30, P31, P32, P33, P34, P35, P36, P37, P4, P6, P7, PAR-01, PAR-02, PAR-03, R-019, R-027, R-032, R-035, R-036, R-038, R-071, R-072, R-100, SCP-01, SEC-8.1, SEQ-01, TYP-02, TYP-06, TYP-07
