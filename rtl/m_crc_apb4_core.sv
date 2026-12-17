/*
 * Project      : VLSIT Open IP Core
 * Author       : Nguyen Quan (user)
 * AI Flow      : Codex RTL specification change
 * AI Flow Page : https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
 * Date         : 2026-12-17
 * Description  : Core-domain command and CRC stream adapter. This functional child owns
 *                job state and the datapath instance. The APB4 top is the structural boundary.
 */
`timescale 1ns/1ps

module m_crc_apb4_core #(
  localparam logic [31:0] LPARA_BUS_DATA_W = 32'd32,
  localparam logic [31:0] LPARA_BUS_BYTES = 32'd4
) (
  // Core clock and reset
  input  wire          i_clk_core,
  input  wire          i_rst_n_core,

  // Job command and result handshake
  input  wire          i_job_req,
  input  wire  [103:0] i_job_cfg,
  output logic         o_job_ack,
  output logic [31:0]  o_job_result,

  // FIFO read interface
  input  wire          i_fifo_empty,
  input  wire  [35:0]  i_fifo_data,
  output logic         o_fifo_rd
);
  typedef enum logic [1:0] {
    ENUM_ST_IDLE = 2'd0,
    ENUM_ST_SEED = 2'd1,
    ENUM_ST_RUN  = 2'd2,
    ENUM_ST_ACK  = 2'd3
  } job_state_type_def;

  job_state_type_def reg_fsm_job_current_state;
  job_state_type_def w_fsm_job_nxt_state;
  logic [103:0] reg_job_cfg;
  logic [31:0]  reg_job_result;
  logic         w_crc_ready;
  logic         w_crc_valid;
  logic         w_input_valid;
  logic [31:0]  w_crc;
  logic [31:0]  w_data;
  logic [3:0]   w_keep;

  // Convert APB low-lane-first bytes to the engine's highest-lane-first stream.
  assign w_data = {i_fifo_data[7:0], i_fifo_data[15:8],
                   i_fifo_data[23:16], i_fifo_data[31:24]};
  // Qualify the leading byte lanes and pop the FIFO on the CRC input handshake.
  assign w_keep = 4'hf << (3'(LPARA_BUS_BYTES) - i_fifo_data[34:32]);
  assign w_input_valid = (reg_fsm_job_current_state == ENUM_ST_RUN) & ~i_fifo_empty;
  assign o_fifo_rd = w_input_valid & w_crc_ready;
  assign o_job_ack = (reg_fsm_job_current_state == ENUM_ST_ACK);
  assign o_job_result = reg_job_result;

  // Advance the command through capture, seed, stream processing and acknowledgement.
  always_comb begin : p_com_job_nxt
    w_fsm_job_nxt_state = reg_fsm_job_current_state;
    case (reg_fsm_job_current_state)
      ENUM_ST_IDLE: begin
        if (i_job_req) begin
          w_fsm_job_nxt_state = ENUM_ST_SEED;
        end
      end
      ENUM_ST_SEED: w_fsm_job_nxt_state = ENUM_ST_RUN;
      ENUM_ST_RUN: begin
        if (w_crc_valid) begin
          w_fsm_job_nxt_state = ENUM_ST_ACK;
        end
      end
      ENUM_ST_ACK: begin
        if (!i_job_req) begin
          w_fsm_job_nxt_state = ENUM_ST_IDLE;
        end
      end
      default: w_fsm_job_nxt_state = ENUM_ST_IDLE;
    endcase
  end

  // Reset the state independently of the job payload registers.
  always_ff @(posedge i_clk_core, negedge i_rst_n_core) begin : p_ff_job_state
    if (!i_rst_n_core) begin
      reg_fsm_job_current_state <= ENUM_ST_IDLE;
    end else begin
      reg_fsm_job_current_state <= w_fsm_job_nxt_state;
    end
  end

  // Capture each command once and hold the result throughout acknowledgement.
  always_ff @(posedge i_clk_core, negedge i_rst_n_core) begin : p_ff_job_data
    if (!i_rst_n_core) begin
      reg_job_cfg <= '0;
      reg_job_result <= '0;
    end else begin
      if ((reg_fsm_job_current_state == ENUM_ST_IDLE) && i_job_req) begin
        reg_job_cfg <= i_job_cfg;
      end
      if ((reg_fsm_job_current_state == ENUM_ST_RUN) && w_crc_valid) begin
        reg_job_result <= w_crc;
      end
    end
  end

  m_crc_parallel_full #(
    .PARA_CRC_W  (LPARA_BUS_DATA_W),
    .PARA_DATA_W (LPARA_BUS_DATA_W),
    .PARA_SW_CFG (32'd1)
  ) u_crc (
    .i_clk_crc     (i_clk_core),
    .i_rst_n_crc   (i_rst_n_core),
    .i_job_start   (reg_fsm_job_current_state == ENUM_ST_SEED),
    .i_cfg_width   (reg_job_cfg[103:98]),
    .i_cfg_ref_in  (reg_job_cfg[97]),
    .i_cfg_ref_out (reg_job_cfg[96]),
    .i_cfg_poly    (reg_job_cfg[95:64]),
    .i_cfg_init    (reg_job_cfg[63:32]),
    .i_cfg_xor     (reg_job_cfg[31:0]),
    .i_data        (w_data),
    .i_keep        (w_keep),
    .i_valid       (w_input_valid),
    .i_last        (i_fifo_data[35]),
    .o_data_ready  (w_crc_ready),
    .o_crc         (w_crc),
    .o_crc_valid   (w_crc_valid),
    .i_crc_ready   (reg_fsm_job_current_state == ENUM_ST_RUN)
  );
endmodule
