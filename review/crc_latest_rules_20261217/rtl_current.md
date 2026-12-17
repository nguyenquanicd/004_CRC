# RTL rule check

Files: m_crc_apb4.sv, m_crc_apb4_bus.sv, m_crc_apb4_core.sv, m_crc_check.sv, m_crc_engine.sv, m_crc_gen.sv, m_crc_initial_value.sv, m_crc_parallel.sv, m_crc_parallel_crcw.sv, m_crc_parallel_full.sv, m_crc_serial.sv

| Level | Rule | File:line | Finding |
|---|---|---|---|
| ERROR | ARI-05 | m_crc_engine.sv:81 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_engine.sv:93 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_engine.sv:96 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_initial_value.sv:52 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel.sv:51 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel_crcw.sv:58 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel_crcw.sv:161 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | ARI-05 | m_crc_parallel_full.sv:55 | remainder operator in synthesizable RTL; use a bounded equivalent implementation |
| ERROR | COM-09 | m_crc_apb4_bus.sv:91 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:91 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:92 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:93 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:93 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:93 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:93 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:93 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:94 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:94 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:95 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:95 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:96 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:97 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:100 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:100 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:101 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:101 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:101 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:101 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:101 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:102 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:110 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:110 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:110 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:110 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:113 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:129 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:138 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:138 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:138 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:138 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:139 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:139 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:140 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:141 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:141 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:141 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:142 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:142 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:143 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:152 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:152 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:152 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:153 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:153 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:153 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:153 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:153 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:154 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:154 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:154 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:154 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:155 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:155 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:156 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:156 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:156 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:156 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:222 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_bus.sv:223 | logical '//' in a value expression: use the bitwise '/'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_core.sv:40 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_core.sv:40 | logical '!' in a value expression: use the bitwise '~'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-09 | m_crc_apb4_core.sv:41 | logical '&&' in a value expression: use the bitwise '&'; &&, // and ! belong in if / for / while / ternary conditions only (COM-09, COM-10, P32) |
| ERROR | COM-13 | m_crc_initial_value.sv:173 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 170): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_parallel.sv:168 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 165): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_parallel_crcw.sv:195 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 192): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | COM-13 | m_crc_serial.sv:128 | `reg_crc_valid` is assigned by two independent statements of one always_ff (first at line 124): merge them into one if / else-if chain or one case / casez with the priority written explicitly (COM-13, P37) |
| ERROR | FIL-04 | m_crc_apb4_bus.sv:169 | statement on the line of the if condition; put the branch statement on its own line, indented two more spaces (FIL-04) |
| ERROR | FIL-04 | m_crc_apb4_bus.sv:179 | statement on the line of the if condition; put the branch statement on its own line, indented two more spaces (FIL-04) |
| ERROR | FIL-04 | m_crc_apb4_core.sv:65 | statement on the line of the if condition; put the branch statement on its own line, indented two more spaces (FIL-04) |
| ERROR | FIL-05 | m_crc_apb4.sv:17 | port 'i_pclk' is not aligned: keyword, type, width and name start in the same columns for every port, each column as narrow as its longest entry (FIL-05) |
| ERROR | FIL-05 | m_crc_apb4_bus.sv:20 | port 'i_paddr' is not aligned: keyword, type, width and name start in the same columns for every port, each column as narrow as its longest entry (FIL-05) |
| ERROR | FIL-05 | m_crc_apb4_core.sv:15 | port 'i_job_cfg' is not aligned: keyword, type, width and name start in the same columns for every port, each column as narrow as its longest entry (FIL-05) |
| ERROR | FIL-06 | m_crc_apb4.sv:17 | the port list starts without a group comment line; declare the ports in functional groups, each with a comment (FIL-06) |
| ERROR | FIL-06 | m_crc_apb4_bus.sv:17 | the port list starts without a group comment line; declare the ports in functional groups, each with a comment (FIL-06) |
| ERROR | FIL-06 | m_crc_apb4_bus.sv:30 | a group of ports starts without a comment line (FIL-06) |
| ERROR | FIL-06 | m_crc_apb4_core.sv:12 | the port list starts without a group comment line; declare the ports in functional groups, each with a comment (FIL-06) |
| ERROR | NAM-TBL | m_crc_apb4_bus.sv:186 | sequential state 'o_job_req' must be named reg_<name> |
| ERROR | NAM-TBL | m_crc_apb4_bus.sv:195 | sequential state 'o_job_req' must be named reg_<name> |
| ERROR | NAM-TBL | m_crc_apb4_bus.sv:200 | sequential state 'o_job_req' must be named reg_<name> |
| ERROR | NAM-TBL | m_crc_apb4_core.sv:48 | sequential state 'o_job_result' must be named reg_<name> |
| ERROR | NAM-TBL | m_crc_apb4_core.sv:61 | sequential state 'o_job_result' must be named reg_<name> |
| ERROR | P21 | m_crc_parallel_full.sv:160 | 'int' is allowed only as the index in a for header |
| ERROR | P34 | m_crc_parallel_full.sv:112 | function 'f_crc_step' reads module signal 'w_cfg_data_bit' by name: pass it as an input argument (COM-06, P34, R-102) |
| ERROR | P34 | m_crc_parallel_full.sv:114 | function 'f_crc_step' reads module signal 'w_cfg_poly' by name: pass it as an input argument (COM-06, P34, R-102) |
| ERROR | P34 | m_crc_parallel_full.sv:160 | function 'f_update_word' reads module signal 'i_cfg_width' by name: pass it as an input argument (COM-06, P34, R-102) |
| ERROR | P34 | m_crc_parallel_full.sv:176 | function 'f_finalize' reads module signal 'i_cfg_ref_out' by name: pass it as an input argument (COM-06, P34, R-102) |
| ERROR | P34 | m_crc_parallel_full.sv:184 | function 'f_finalize' reads module signal 'w_cfg_shift' by name: pass it as an input argument (COM-06, P34, R-102) |
| ERROR | P34 | m_crc_parallel_full.sv:184 | function 'f_finalize' reads module signal 'i_cfg_xor' by name: pass it as an input argument (COM-06, P34, R-102) |
| ERROR | PAR-01 | m_crc_apb4.sv:34 | localparam 'LPARA_FIFO_PTR_W' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:43 | localparam 'LPARA_VERSION' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:43 | localparam 'LPARA_VERSION' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:44 | localparam 'LPARA_CTRL' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:44 | localparam 'LPARA_CTRL' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:45 | localparam 'LPARA_CFG' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:45 | localparam 'LPARA_CFG' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:46 | localparam 'LPARA_POLY' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:46 | localparam 'LPARA_POLY' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:47 | localparam 'LPARA_INIT' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:47 | localparam 'LPARA_INIT' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:48 | localparam 'LPARA_XOR_OUT' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:48 | localparam 'LPARA_XOR_OUT' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:49 | localparam 'LPARA_LENGTH_LO' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:49 | localparam 'LPARA_LENGTH_LO' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:50 | localparam 'LPARA_LENGTH_HI' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:50 | localparam 'LPARA_LENGTH_HI' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:51 | localparam 'LPARA_DATA' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:51 | localparam 'LPARA_DATA' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:52 | localparam 'LPARA_RESULT' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:52 | localparam 'LPARA_RESULT' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:53 | localparam 'LPARA_STATUS' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:53 | localparam 'LPARA_STATUS' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:54 | localparam 'LPARA_IRQ_ENABLE' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:54 | localparam 'LPARA_IRQ_ENABLE' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:55 | localparam 'LPARA_IRQ_STATUS' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:55 | localparam 'LPARA_IRQ_STATUS' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:56 | localparam 'LPARA_FIFO_CAPACITY' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:56 | localparam 'LPARA_FIFO_CAPACITY' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_bus.sv:57 | localparam 'LPARA_CFG_MASK' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_core.sv:22 | localparam 'LPARA_IDLE' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_core.sv:22 | localparam 'LPARA_IDLE' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_core.sv:23 | localparam 'LPARA_SEED' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_core.sv:23 | localparam 'LPARA_SEED' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_core.sv:24 | localparam 'LPARA_RUN' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_core.sv:24 | localparam 'LPARA_RUN' must be in the parameter port list, directly after the parameters |
| ERROR | PAR-01 | m_crc_apb4_core.sv:25 | localparam 'LPARA_ACK' must be declared 'localparam logic [31:0] LPARA_<NAME>' |
| ERROR | PAR-01 | m_crc_apb4_core.sv:25 | localparam 'LPARA_ACK' must be in the parameter port list, directly after the parameters |
| ERROR | R-019 | m_crc_apb4_bus.sv:195 | if / else-if chain with 3 conditions: write it as case or casez (R-019) |
| ERROR | R-019 | m_crc_apb4_bus.sv:211 | if / else-if chain with 3 conditions: write it as case or casez (R-019) |
| WARN | CMT-01 | m_crc_apb4_bus.sv:91 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_apb4_bus.sv:98 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_apb4_bus.sv:138 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_apb4_bus.sv:140 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_apb4_bus.sv:148 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_apb4_bus.sv:154 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_apb4_bus.sv:158 | no functional comment before this process |
| WARN | CMT-01 | m_crc_apb4_bus.sv:185 | no functional comment before this process |
| WARN | CMT-01 | m_crc_apb4_bus.sv:210 | no functional comment before this process |
| WARN | CMT-01 | m_crc_apb4_core.sv:39 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_parallel_full.sv:101 | no functional comment before this assign group |
| WARN | CMT-01 | m_crc_parallel_full.sv:103 | no functional comment before this assign group |
| WARN | HIE-02 | m_crc_apb4_core.sv:10 | module has instances and also logic; a structural top should contain instances only (HIE-02) |
| WARN | HIE-02 | m_crc_check.sv:10 | module has instances and also logic; a structural top should contain instances only (HIE-02) |
| WARN | NAM-08 | m_crc_apb4.sv:49 | signal 'w_fifo_write_data' spells out 'write'; NAM-08 writes 'wr' |
| WARN | NAM-08 | m_crc_apb4.sv:50 | signal 'w_fifo_read_data' spells out 'read'; NAM-08 writes 'rd' |
| WARN | NAM-08 | m_crc_apb4.sv:61 | instance 'u_bus_reset' spells out 'reset'; NAM-08 writes 'rst' |
| WARN | NAM-08 | m_crc_apb4.sv:67 | instance 'u_core_reset' spells out 'reset'; NAM-08 writes 'rst' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:49 | localparam 'LPARA_LENGTH_LO' spells out 'length'; NAM-08 writes 'len' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:50 | localparam 'LPARA_LENGTH_HI' spells out 'length'; NAM-08 writes 'len' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:53 | localparam 'LPARA_STATUS' spells out 'status'; NAM-08 writes 'sts' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:54 | localparam 'LPARA_IRQ_ENABLE' spells out 'enable'; NAM-08 writes 'en' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:55 | localparam 'LPARA_IRQ_STATUS' spells out 'status'; NAM-08 writes 'sts' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:63 | signal 'reg_length' spells out 'length'; NAM-08 writes 'len' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:69 | signal 'reg_irq_enable' spells out 'enable'; NAM-08 writes 'en' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:70 | signal 'reg_irq_status' spells out 'status'; NAM-08 writes 'sts' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:76 | signal 'w_decode_error' spells out 'error'; NAM-08 writes 'err' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:77 | signal 'w_write' spells out 'write'; NAM-08 writes 'wr' |
| WARN | NAM-08 | m_crc_apb4_bus.sv:88 | signal 'w_write_mask' spells out 'write'; NAM-08 writes 'wr' |
| WARN | PAR-03 | m_crc_apb4.sv:109 | literal 32'd36 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4.sv:134 | literal 32'd104 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4.sv:136 | literal 32'd2 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4.sv:164 | literal 32'd2 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_bus.sv:94 | literal 6'd2 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_bus.sv:98 | literal 64'd4 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_bus.sv:144 | literal 64'd4 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_bus.sv:145 | literal 8 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_bus.sv:160 | literal 32'd8 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_bus.sv:161 | literal 32'd7 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_core.sv:39 | literal 3'd4 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_core.sv:72 | literal 32'd32 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | PAR-03 | m_crc_apb4_core.sv:73 | literal 32'd32 may be a magic number (P10); name it with a parameter, localparam or enum member |
| WARN | SEQ-01 | m_crc_apb4_bus.sv:158 | always_ff clock 'i_pclk' is not named i_clk_<domain> |
| WARN | SEQ-01 | m_crc_apb4_bus.sv:185 | always_ff clock 'i_pclk' is not named i_clk_<domain> |
| WARN | SEQ-01 | m_crc_apb4_bus.sv:210 | always_ff clock 'i_pclk' is not named i_clk_<domain> |

Rules failed: ARI-05, COM-09, COM-13, FIL-04, FIL-05, FIL-06, NAM-TBL, P21, P34, PAR-01, R-019
Rules warned: CMT-01, HIE-02, NAM-08, PAR-03, SEQ-01
Rules clean: ARI-04, CMT-05, COM-02, COM-03, COM-04, COM-06, COM-07, COM-10, COM-11, COM-12, ENM-01, ENM-03, ENM-04, ENM-05, ENM-06, FIL-01, FIL-02, FIL-03, HIE-01, HIE-03, HIE-05, NAM-07, NAM-09, P1, P11, P12, P13, P14, P17, P18, P19, P2, P20, P22, P24, P25, P26, P27, P29, P3, P30, P31, P32, P33, P35, P36, P37, P4, P6, P7, PAR-02, R-027, R-032, R-035, R-036, R-038, R-071, R-072, R-100, SCP-01, SEC-8.1, TYP-02, TYP-06, TYP-07
