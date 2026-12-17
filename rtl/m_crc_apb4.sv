/*
 * Project      : VLSIT Open IP Core
 * Author       : Nguyen Quan (user)
 * AI Flow      : Codex RTL specification change
 * AI Flow Page : https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
 * Date         : 2026-12-17
 * Description  : Structural APB4 CRC top with BUS and CORE clock domains.
 */
`timescale 1ns/1ps

module m_crc_apb4 #(
  // Parameter Description: Number of entries in the asynchronous payload FIFO.
  // Parameter values: Powers of two from 2 through 1024; default is 16.
  // Parameter unit: count
  parameter logic [31:0] PARA_FIFO_DEPTH = 32'd16,
  localparam logic [31:0] LPARA_FIFO_PTR_W = $clog2(PARA_FIFO_DEPTH) + 32'd1,
  localparam logic [31:0] LPARA_FIFO_WORD_W = 32'd36,
  localparam logic [31:0] LPARA_JOB_CFG_W = 32'd104,
  localparam logic [31:0] LPARA_RESULT_W = 32'd32,
  localparam logic [31:0] LPARA_IP_VERSION = 32'h0001_0001,
  localparam logic [31:0] LPARA_FIFO_DEPTH_MIN = 32'd2,
  localparam logic [31:0] LPARA_FIFO_DEPTH_MAX = 32'd1024,
  localparam logic [31:0] LPARA_CDC_DST_CAPTURE = 32'd1,
  localparam logic [31:0] LPARA_CDC_ACK_REGISTER = 32'd2
) (
  // Bus and core clocks and common reset
  input  wire         i_pclk,
  input  wire         i_preset_n,
  input  wire         i_clk_core,

  // APB4 access
  input  wire  [15:0] i_paddr,
  input  wire         i_psel,
  input  wire         i_penable,
  input  wire         i_pwrite,
  input  wire  [31:0] i_pwdata,
  input  wire  [3:0]  i_pstrb,
  input  wire  [2:0]  i_pprot,
  output logic [31:0] o_prdata,
  output logic        o_pready,
  output logic        o_pslverr,

  // DMA handshake and interrupt
  input  wire         i_dma_ack,
  output logic        o_dma_req,
  output logic        o_irq
);
  logic         w_rst_n_bus;
  logic         w_rst_n_core;
  logic         w_core_ready;
  logic         w_fifo_wr;
  logic         w_fifo_rd;
  logic         w_fifo_full;
  logic         w_fifo_empty;
  logic         w_unused_full_thr;
  logic         w_unused_overflow;
  logic         w_unused_sw_rst_busy;
  logic         w_unused_empty_thr;
  logic         w_unused_underflow;
  logic         w_unused_rd_blk;
  logic [35:0]  w_fifo_wr_data;
  logic [35:0]  w_fifo_rd_data;
  logic         w_bus_req;
  logic         w_bus_ack;
  logic [103:0] w_bus_cfg;
  logic [103:0] w_bus_result;
  logic         w_core_req;
  logic         w_core_ack;
  logic [103:0] w_core_cfg;
  logic [31:0]  w_core_result;
  logic [31:0]  w_version;

  // Protection policy is owned by the system interconnect. PPROT is accepted for all accesses.
  m_vlsit_rst_sync u_bus_rst (
    .i_clk_dst   (i_pclk),
    .i_rst_n_src (i_preset_n),
    .o_rst_n_dst (w_rst_n_bus)
  );

  m_vlsit_rst_sync u_core_rst (
    .i_clk_dst   (i_clk_core),
    .i_rst_n_src (i_preset_n),
    .o_rst_n_dst (w_rst_n_core)
  );

  m_vlsit_afifo_cell_sync u_core_ready (
    .i_clk_dst   (i_pclk),
    .i_rst_n_dst (w_rst_n_bus),
    .i_d         (w_rst_n_core),
    .o_q         (w_core_ready)
  );

  // Tie the read-only software version to the approved major and minor value.
  m_vlsit_tie #(
    .PARA_TIE_WIDTH (LPARA_RESULT_W),
    .PARA_TIE_VALUE (LPARA_IP_VERSION)
  ) u_ip_version (
    .o_tie (w_version)
  );

  m_crc_apb4_bus #(
    .PARA_FIFO_DEPTH (PARA_FIFO_DEPTH)
  ) u_bus (
    .i_clk_bus     (i_pclk),
    .i_rst_n_bus   (w_rst_n_bus),
    .i_core_ready  (w_core_ready),
    .i_paddr       (i_paddr),
    .i_psel        (i_psel),
    .i_penable     (i_penable),
    .i_pwrite      (i_pwrite),
    .i_pwdata      (i_pwdata),
    .i_pstrb       (i_pstrb),
    .o_prdata      (o_prdata),
    .o_pready      (o_pready),
    .o_pslverr     (o_pslverr),
    .i_dma_ack     (i_dma_ack),
    .o_dma_req     (o_dma_req),
    .o_irq         (o_irq),
    .i_fifo_full   (w_fifo_full),
    .o_fifo_wr     (w_fifo_wr),
    .o_fifo_data   (w_fifo_wr_data),
    .o_job_req     (w_bus_req),
    .o_job_cfg     (w_bus_cfg),
    .i_job_ack     (w_bus_ack),
    .i_job_result  (w_bus_result[31:0]),
    .i_version     (w_version)
  );

  m_vlsit_afifo_top #(
    .PARA_AFIFO_DEPTH   (PARA_FIFO_DEPTH),
    .PARA_AFIFO_DATA_W  (LPARA_FIFO_WORD_W)
  ) u_fifo (
    .i_clk_wr      (i_pclk),
    .i_rst_n_wr    (w_rst_n_bus),
    .i_wr_en       (w_fifo_wr),
    .i_wr_data     (w_fifo_wr_data),
    .i_full_thr    (LPARA_FIFO_PTR_W'(0)),
    .o_full        (w_fifo_full),
    .o_full_thr    (w_unused_full_thr),
    .o_overflow    (w_unused_overflow),
    .i_rst_n_sw    (1'b1),
    .o_sw_rst_busy (w_unused_sw_rst_busy),
    .i_clk_rd      (i_clk_core),
    .i_rst_n_rd    (w_rst_n_core),
    .i_rd_en       (w_fifo_rd),
    .i_empty_thr   (LPARA_FIFO_PTR_W'(0)),
    .o_rd_data     (w_fifo_rd_data),
    .o_empty       (w_fifo_empty),
    .o_empty_thr   (w_unused_empty_thr),
    .o_underflow   (w_unused_underflow),
    .o_rd_blk      (w_unused_rd_blk)
  );

  // The command is captured in CORE; the completion and result cross back as one bundle.
  m_vlsit_ahs4_top #(
    .PARA_AHS4_DATA_W        (LPARA_JOB_CFG_W),
    .PARA_AHS4_DST_MODE      (LPARA_CDC_DST_CAPTURE),
    .PARA_AHS4_ACK_DATA_MODE (LPARA_CDC_ACK_REGISTER)
  ) u_job_cdc (
    .i_clk_src   (i_pclk),
    .i_rst_n_src (w_rst_n_bus),
    .i_req       (w_bus_req),
    .i_data      (w_bus_cfg),
    .o_ack       (w_bus_ack),
    .o_ack_data  (w_bus_result),
    .i_clk_dst   (i_clk_core),
    .i_rst_n_dst (w_rst_n_core),
    .o_req       (w_core_req),
    .o_data      (w_core_cfg),
    .i_ack       (w_core_ack),
    .i_ack_data  ({72'd0, w_core_result})
  );

  m_crc_apb4_core u_core (
    .i_clk_core   (i_clk_core),
    .i_rst_n_core (w_rst_n_core),
    .i_job_req    (w_core_req),
    .i_job_cfg    (w_core_cfg),
    .o_job_ack    (w_core_ack),
    .o_job_result (w_core_result),
    .i_fifo_empty (w_fifo_empty),
    .i_fifo_data  (w_fifo_rd_data),
    .o_fifo_rd    (w_fifo_rd)
  );

  if ((PARA_FIFO_DEPTH < LPARA_FIFO_DEPTH_MIN) || (PARA_FIFO_DEPTH > LPARA_FIFO_DEPTH_MAX) ||
      ((PARA_FIFO_DEPTH & (PARA_FIFO_DEPTH - 32'd1)) != 32'd0)) begin : gen_invalid_fifo_depth
    m_crc_invalid_config u_invalid_config ();
  end
endmodule
