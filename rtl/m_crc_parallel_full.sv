/*
 * Project      : VLSIT Common RTL library
 * Author       : Nguyen Quan and Claude Sonnet 5.5 (user)
 * AI Flow      : VLSIT RTL Generator AI Automation Flow
 * AI Flow Page : https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
 * Date         : 2026-10-27
 * Description  : Parallel CRC with reflected input mapping and XOR finalization.
 */
`timescale 1ns/1ps

module m_crc_parallel_full #(
  // Parameter Description: Width of the CRC state and result.
  // Parameter values: Legal range is 2 to 32; default is 8.
  // Parameter unit: bit
  parameter logic [31:0] PARA_CRC_W = 32'd8,
  // Parameter Description: Width of each input word; must be byte-multiple.
  // Parameter values: Legal range is 8 to 256 in multiples of 8; default is 32.
  // Parameter unit: bit
  parameter logic [31:0] PARA_DATA_W = 32'd32,
  // Parameter Description: Low-order coefficients of the CRC polynomial.
  // Parameter values: Nonzero, odd, and limited to PARA_CRC_W bits; default is 7.
  // Parameter unit: none
  parameter logic [31:0] PARA_CRC_POLY = 32'h0000_0007,
  // Parameter Description: Initial CRC state loaded at the start of each frame.
  // Parameter values: PARA_CRC_W bits; default is 0.
  // Parameter unit: none
  parameter logic [31:0] PARA_CRC_INIT = 32'h0000_0000,
  // Parameter Description: XOR mask applied after output reflection.
  // Parameter values: PARA_CRC_W bits; default is 0.
  // Parameter unit: none
  parameter logic [31:0] PARA_CRC_XOR_OUT = 32'h0000_0000,
  // Parameter Description: Reverse bit order within each valid input byte when set.
  // Parameter values: 0 or 1; default is 0.
  // Parameter unit: none
  parameter logic [31:0] PARA_CRC_REF_IN = 32'd0,
  // Parameter Description: Reverse the CRC result before applying XOR_OUT.
  // Parameter values: 0 or 1; default is 0.
  // Parameter unit: none
  parameter logic [31:0] PARA_CRC_REF_OUT = 32'd0,
  // Parameter Description: Enable the per-job software configuration ports.
  // Parameter values: 0 for legacy fixed configuration, 1 for software configuration.
  // Parameter unit: none
  parameter logic [31:0] PARA_SW_CFG = 32'd0,
  localparam logic [31:0] LPARA_CRC_W_MIN = 32'd2,
  localparam logic [31:0] LPARA_CRC_W_MAX = 32'd32,
  localparam logic [31:0] LPARA_CRC_W_DFLT = 32'd8,
  localparam logic [31:0] LPARA_WORD_MIN = 32'd8,
  localparam logic [31:0] LPARA_WORD_MAX = 32'd256,
  localparam logic [31:0] LPARA_BITS_PER_BYTE = 32'd8,
  localparam logic [31:0] LPARA_CRC_W =
    ((PARA_CRC_W >= LPARA_CRC_W_MIN) && (PARA_CRC_W <= LPARA_CRC_W_MAX)) ?
      PARA_CRC_W : LPARA_CRC_W_DFLT,
  localparam logic [31:0] LPARA_DATA_W =
    ((PARA_DATA_W >= LPARA_WORD_MIN) && (PARA_DATA_W <= LPARA_WORD_MAX) &&
     ((PARA_DATA_W & (LPARA_BITS_PER_BYTE - 32'd1)) == 32'd0)) ? PARA_DATA_W : LPARA_WORD_MIN,
  localparam logic [31:0] LPARA_KEEP_W = LPARA_DATA_W / LPARA_BITS_PER_BYTE
) (
  // Clock and reset
  input  wire                     i_clk_crc,
  input  wire                     i_rst_n_crc,

  // Word payload stream
  input  wire  [LPARA_DATA_W-1:0] i_data,
  input  wire  [LPARA_KEEP_W-1:0] i_keep,
  input  wire                     i_valid,
  input  wire                     i_last,
  output logic                    o_data_ready,

  // CRC result handshake
  output logic [LPARA_CRC_W-1:0]  o_crc,
  output logic                    o_crc_valid,
  input  wire                     i_crc_ready,

  // Latched job configuration. These ports are ignored in fixed configuration.
  input  wire                     i_job_start,
  input  wire  [5:0]              i_cfg_width,
  input  wire  [LPARA_CRC_W-1:0] i_cfg_poly,
  input  wire  [LPARA_CRC_W-1:0] i_cfg_init,
  input  wire  [LPARA_CRC_W-1:0] i_cfg_xor,
  input  wire                     i_cfg_ref_in,
  input  wire                     i_cfg_ref_out);

  logic [LPARA_CRC_W-1:0] reg_crc_state;
  logic [LPARA_CRC_W-1:0] reg_crc_output;
  logic [LPARA_DATA_W-1:0] reg_data;
  logic [LPARA_DATA_W-1:0] w_reflected_data;
  logic [LPARA_KEEP_W-1:0] reg_keep;
  logic [LPARA_CRC_W-1:0] w_crc_nxt;
  logic                   reg_last;
  logic                   reg_busy;
  logic                   reg_crc_valid;
  logic                   w_crc_done;
  logic [31:0]            w_cfg_shift;
  logic [LPARA_CRC_W-1:0] w_cfg_data_bit;
  logic [LPARA_CRC_W-1:0] w_cfg_poly;
  logic [LPARA_CRC_W-1:0] w_cfg_init;
  logic                   w_reflect_crc;

  // Align the software CRC state to the fixed feedback tap at the MSB.
  assign w_cfg_shift = LPARA_CRC_W - 32'(i_cfg_width);
  assign w_cfg_data_bit = (PARA_SW_CFG != 0) ?
                          (LPARA_CRC_W'(1) << w_cfg_shift) : LPARA_CRC_W'(1);
  // Align the feedback polynomial and seed in software-configurable mode.
  assign w_cfg_poly = (PARA_SW_CFG != 0) ?
                      (i_cfg_poly << w_cfg_shift) : PARA_CRC_POLY[LPARA_CRC_W-1:0];
  // Select the seed loaded at the beginning of each message.
  assign w_cfg_init = (PARA_SW_CFG != 0) ?
                      (i_cfg_init << w_cfg_shift) : PARA_CRC_INIT[LPARA_CRC_W-1:0];
  // Use the configured output reflection at finalization.
  assign w_reflect_crc = (PARA_SW_CFG != 0) ? i_cfg_ref_out : (PARA_CRC_REF_OUT == 32'd1);

  // Shift one payload bit into the aligned state and apply polynomial feedback.
  function automatic logic [LPARA_CRC_W-1:0] f_crc_step(
    input logic [LPARA_CRC_W-1:0] i_crc,
    input logic                   i_data_bit,
    input logic [LPARA_CRC_W-1:0] i_data_mask,
    input logic [LPARA_CRC_W-1:0] i_poly
  );
    logic [LPARA_CRC_W-1:0] w_shifted_crc;
    begin
      w_shifted_crc = (i_crc << 1) | (i_data_bit ? i_data_mask : '0);
      if (i_crc[LPARA_CRC_W-1]) begin
        f_crc_step = w_shifted_crc ^ i_poly;
      end else begin
        f_crc_step = w_shifted_crc;
      end
    end
  endfunction

  function automatic logic [LPARA_DATA_W-1:0] f_reflect_word(
    input logic [LPARA_DATA_W-1:0] i_data_word
  );
    logic [LPARA_DATA_W-1:0] w_data_reflected;
    begin
      w_data_reflected = '0;
      for (int byte_idx = LPARA_KEEP_W; byte_idx > 0; byte_idx--) begin
        for (int bit_idx = 0; bit_idx < LPARA_BITS_PER_BYTE; bit_idx++) begin
          w_data_reflected[((byte_idx-1)*LPARA_BITS_PER_BYTE)+bit_idx] =
            i_data_word[((byte_idx-1)*LPARA_BITS_PER_BYTE)+
                        (LPARA_BITS_PER_BYTE-32'd1-bit_idx)];
        end
      end
      f_reflect_word = w_data_reflected;
    end
  endfunction

  // Fold enabled lanes in order and append the requested number of zero bits.
  function automatic logic [LPARA_CRC_W-1:0] f_update_word(
    input logic [LPARA_CRC_W-1:0] i_crc,
    input logic [LPARA_DATA_W-1:0] i_data_word,
    input logic [LPARA_KEEP_W-1:0] i_keep_word,
    input logic                   i_augment,
    input logic [5:0]             i_width,
    input logic [LPARA_CRC_W-1:0] i_data_mask,
    input logic [LPARA_CRC_W-1:0] i_poly
  );
    logic [LPARA_CRC_W-1:0] w_crc;
    begin
      w_crc = i_crc;
      for (int byte_idx = LPARA_KEEP_W; byte_idx > 0; byte_idx--) begin
        if (i_keep_word[byte_idx-1]) begin
          for (int bit_idx = 0; bit_idx < LPARA_BITS_PER_BYTE; bit_idx++) begin
            w_crc = f_crc_step(
              w_crc,
              i_data_word[((byte_idx-1)*LPARA_BITS_PER_BYTE)+
                          (LPARA_BITS_PER_BYTE-32'd1-bit_idx)],
              i_data_mask,
              i_poly
            );
          end
        end
      end
      if (i_augment) begin
        for (int aug_idx = 0; aug_idx < LPARA_CRC_W; aug_idx++) begin
          if ((PARA_SW_CFG == 0) || (aug_idx < 32'(i_width))) begin
            w_crc = f_crc_step(w_crc, 1'b0, i_data_mask, i_poly);
          end
        end
      end
      f_update_word = w_crc;
    end
  endfunction

  // Reflect when requested, right-align software CRCs, then apply the result mask.
  function automatic logic [LPARA_CRC_W-1:0] f_finalize(
    input logic [LPARA_CRC_W-1:0] i_crc,
    input logic                   i_reflect,
    input logic [31:0]            i_shift,
    input logic [LPARA_CRC_W-1:0] i_sw_xor
  );
    logic [LPARA_CRC_W-1:0] w_reflected_crc;
    begin
      w_reflected_crc = '0;
      for (int idx = 0; idx < LPARA_CRC_W; idx++) begin
        if (i_reflect) begin
          w_reflected_crc[idx] = i_crc[LPARA_CRC_W-1-idx];
        end else begin
          w_reflected_crc[idx] = i_crc[idx];
        end
      end
      if (PARA_SW_CFG != 0) begin
        f_finalize = (i_reflect ? w_reflected_crc : (w_reflected_crc >> i_shift)) ^ i_sw_xor;
      end else begin
        f_finalize = w_reflected_crc ^ PARA_CRC_XOR_OUT[LPARA_CRC_W-1:0];
      end
    end
  endfunction

  // Calculate a beat recurrence and include augmentation only on the final beat.
  always_comb begin : p_com_word_crc
    w_reflected_data = reg_data;
    if ((PARA_SW_CFG != 0) ? i_cfg_ref_in : (PARA_CRC_REF_IN == 32'd1)) begin
      w_reflected_data = f_reflect_word(reg_data);
    end
    w_crc_nxt = f_update_word(reg_crc_state, w_reflected_data, reg_keep, reg_last,
                              i_cfg_width, w_cfg_data_bit, w_cfg_poly);
  end

  // Capture each beat, process it in one recurrence cycle, and hold the result.
  always_ff @(posedge i_clk_crc) begin : p_ff_word_crc
    if (!i_rst_n_crc) begin
      reg_crc_state <= PARA_CRC_INIT[LPARA_CRC_W-1:0];
      reg_crc_output <= '0;
      reg_data <= '0;
      reg_keep <= '0;
      reg_last <= 1'b0;
      reg_busy <= 1'b0;
    end else if ((PARA_SW_CFG != 0) && i_job_start) begin
      reg_crc_state <= w_cfg_init;
    end else begin
      if (reg_busy) begin
        if (reg_last) begin
          reg_crc_output <= f_finalize(w_crc_nxt, w_reflect_crc, w_cfg_shift, i_cfg_xor);
          reg_crc_state <= w_cfg_init;
        end else begin
          reg_crc_state <= w_crc_nxt;
        end
        reg_busy <= 1'b0;
      end else if (i_valid && o_data_ready) begin
        reg_data <= i_data;
        reg_keep <= i_keep;
        reg_last <= i_last;
        reg_busy <= 1'b1;
      end
    end
  end

  // Flag the cycle that finalizes a message result.
  assign w_crc_done = ~((PARA_SW_CFG != 32'd0) & i_job_start) & reg_busy & reg_last;

  // Hold the result valid flag; a new result has priority over the handshake.
  always_ff @(posedge i_clk_crc) begin : p_ff_crc_valid
    if (!i_rst_n_crc) begin
      reg_crc_valid <= 1'b0;
    end else if (w_crc_done) begin
      reg_crc_valid <= 1'b1;
    end else if (reg_crc_valid && i_crc_ready) begin
      reg_crc_valid <= 1'b0;
    end
  end

  // Keep this channel ready only when its beat stage and result stage are free.
  always_comb begin : p_com_stream_ready
    o_data_ready = 1'b0;
    if (i_rst_n_crc && !reg_busy && !reg_crc_valid) begin
      o_data_ready = 1'b1;
    end
  end

  // Expose registered CRC result state at the module boundary.
  assign o_crc = reg_crc_output;
  assign o_crc_valid = reg_crc_valid;

endmodule
