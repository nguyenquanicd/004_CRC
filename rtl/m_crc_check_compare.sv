/*
 * Project      : VLSIT Common RTL library
 * Author       : Nguyen Quan and Claude Sonnet 5.5 (user)
 * AI Flow      : VLSIT RTL Generator AI Automation Flow
 * AI Flow Page : https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
 * Date         : 2026-12-17
 * Description  : Captures the checker reference CRC and compares it with the method result.
 */
`timescale 1ns/1ps

module m_crc_check_compare #(
  // Parameter Description: Width of the CRC state and result.
  // Parameter values: Legal range is 2 to 32; default is 8.
  // Parameter unit: bit
  parameter logic [31:0] PARA_CRC_W = 32'd8,
  localparam logic [31:0] LPARA_CRC_W_MIN = 32'd2,
  localparam logic [31:0] LPARA_CRC_W_MAX = 32'd32,
  localparam logic [31:0] LPARA_CRC_W_DFLT = 32'd8,
  localparam logic [31:0] LPARA_CRC_W =
    ((PARA_CRC_W >= LPARA_CRC_W_MIN) && (PARA_CRC_W <= LPARA_CRC_W_MAX)) ?
      PARA_CRC_W : LPARA_CRC_W_DFLT
) (
  // Clock and reset
  input  wire                     i_clk_crc,
  input  wire                     i_rst_n_crc,

  // Checker stream final-beat qualifiers and reference CRC
  input  wire                     i_valid,
  input  wire                     i_last,
  input  wire  [LPARA_CRC_W-1:0]  i_check_crc,

  // Selected method interface
  input  wire                     i_method_data_ready,
  input  wire  [LPARA_CRC_W-1:0]  i_method_crc,
  input  wire                     i_method_crc_valid,

  // Checker stream ready and result
  output logic                    o_data_ready,
  output logic                    o_check_pass,
  output logic                    o_check_crc_valid);

  logic [LPARA_CRC_W-1:0] reg_check_crc_ref;

  // Capture the reference only with an accepted final checker beat.
  always_ff @(posedge i_clk_crc) begin : p_ff_check_reference
    if (!i_rst_n_crc) begin
      reg_check_crc_ref <= '0;
    end else if (i_valid && i_method_data_ready && i_last) begin
      reg_check_crc_ref <= i_check_crc;
    end
  end

  // Compare the finalized method result with the reference sampled on the final beat.
  assign o_data_ready = i_method_data_ready;
  assign o_check_crc_valid = i_method_crc_valid;
  assign o_check_pass = i_method_crc_valid & (i_method_crc == reg_check_crc_ref);

endmodule
