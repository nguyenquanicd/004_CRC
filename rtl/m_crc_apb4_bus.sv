/*
 * Project      : VLSIT Open IP Core
 * Author       : Nguyen Quan (user)
 * AI Flow      : Codex RTL specification change
 * AI Flow Page : https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
 * Date         : 2026-12-17
 * Description  : APB4 register access, job accounting, interrupt and DMA credit handling.
 */
`timescale 1ns/1ps

module m_crc_apb4_bus #(
  // Parameter Description: Configured data FIFO capacity exposed in the register map.
  // Parameter values: Powers of two from 2 through 1024; default is 16.
  // Parameter unit: count
  parameter logic [31:0] PARA_FIFO_DEPTH = 32'd16,
  localparam logic [31:0] LPARA_VERSION = 32'h0000,
  localparam logic [31:0] LPARA_CTRL = 32'h0004,
  localparam logic [31:0] LPARA_CFG = 32'h0008,
  localparam logic [31:0] LPARA_POLY = 32'h000c,
  localparam logic [31:0] LPARA_INIT = 32'h0010,
  localparam logic [31:0] LPARA_XOR_OUT = 32'h0014,
  localparam logic [31:0] LPARA_LEN_LO = 32'h0018,
  localparam logic [31:0] LPARA_LEN_HI = 32'h001c,
  localparam logic [31:0] LPARA_DATA = 32'h0020,
  localparam logic [31:0] LPARA_RESULT = 32'h0024,
  localparam logic [31:0] LPARA_STS = 32'h0028,
  localparam logic [31:0] LPARA_IRQ_EN = 32'h002c,
  localparam logic [31:0] LPARA_IRQ_STS = 32'h0030,
  localparam logic [31:0] LPARA_FIFO_CAPACITY = 32'h0034,
  localparam logic [31:0] LPARA_CFG_MASK = 32'h0000_033f,
  localparam logic [31:0] LPARA_INIT_CFG = 32'd8,
  localparam logic [31:0] LPARA_INIT_POLY = 32'd7,
  localparam logic [31:0] LPARA_BEAT_BYTES = 32'd4,
  localparam logic [31:0] LPARA_BYTE_BITS = 32'd8,
  localparam logic [31:0] LPARA_MIN_CRC_W = 32'd2,
  localparam logic [31:0] LPARA_MAX_CRC_W = 32'd32
) (
  // Bus clock and reset
  input  wire          i_clk_bus,
  input  wire          i_rst_n_bus,
  input  wire          i_core_ready,

  // APB access
  input  wire  [15:0]  i_paddr,
  input  wire          i_psel,
  input  wire          i_penable,
  input  wire          i_pwrite,
  input  wire  [31:0]  i_pwdata,
  input  wire  [3:0]   i_pstrb,
  output logic [31:0]  o_prdata,
  output logic         o_pready,
  output logic         o_pslverr,

  // DMA handshake and interrupt
  input  wire          i_dma_ack,
  output logic         o_dma_req,
  output logic         o_irq,

  // FIFO write interface
  input  wire          i_fifo_full,
  output logic         o_fifo_wr,
  output logic [35:0]  o_fifo_data,

  // Job command and result handshake
  output logic         o_job_req,
  output logic [103:0] o_job_cfg,
  input  wire          i_job_ack,
  input  wire  [31:0]  i_job_result,
  input  wire  [31:0]  i_version
);
  logic [31:0] reg_cfg;
  logic [31:0] reg_poly;
  logic [31:0] reg_init;
  logic [31:0] reg_xor;
  logic [63:0] reg_len;
  logic [63:0] reg_remaining;
  logic [31:0] reg_result;
  logic        reg_result_valid;
  logic        reg_sw_dma;
  logic        reg_job_req;
  logic        reg_job_dma;
  logic [1:0]  reg_irq_en;
  logic [1:0]  reg_irq_sts;
  logic        reg_dma_credit;
  logic        reg_dma_ack_seen;
  logic        reg_dma_data_seen;

  logic        w_access;
  logic        w_decode_err;
  logic        w_wr;
  logic        w_start_bit;
  logic        w_start;
  logic        w_job_ready;
  logic        w_cfg_valid;
  logic        w_job_done;
  logic        w_dma_retire;
  logic        w_dma_issue;
  logic        w_data_legal;
  logic [2:0]  w_byte_count;
  logic [3:0]  w_data_mask;
  logic [31:0] w_wr_mask;
  logic [1:0]  w_irq_clear;

  // Decode the active APB access and check the submitted job configuration.
  assign w_access = i_rst_n_bus & i_psel & i_penable;
  assign w_start_bit = i_pstrb[0] & i_pwdata[0];
  assign w_job_ready = i_rst_n_bus & i_core_ready & ~o_job_req & ~i_job_ack;
  assign w_cfg_valid = (reg_cfg[5:0] >= 6'(LPARA_MIN_CRC_W)) & (reg_cfg[5:0] <= 6'(LPARA_MAX_CRC_W)) &
                       reg_poly[0] & ((reg_poly >> reg_cfg[5:0]) == 32'd0) &
                       ((reg_init >> reg_cfg[5:0]) == 32'd0) &
                       ((reg_xor >> reg_cfg[5:0]) == 32'd0) & (reg_len != 64'd0);
  // Determine the byte count and legal lane mask of the next payload beat.
  assign w_byte_count = (reg_remaining >= 64'(LPARA_BEAT_BYTES)) ? 3'(LPARA_BEAT_BYTES) : reg_remaining[2:0];
  assign w_data_mask = 4'((5'd1 << w_byte_count) - 5'd1);
  assign w_data_legal = o_job_req & (reg_remaining != 64'd0) &
                       (~reg_job_dma | (reg_dma_credit & ~reg_dma_data_seen)) &
                       ((i_pstrb == w_data_mask) | (i_pstrb == 4'hf));

  // Reject invalid accesses immediately. Only a legal DATA write can stall on a full FIFO.
  always_comb begin : p_com_apb_decode
    o_prdata = '0;
    w_decode_err = 1'b0;
    if (i_pwrite) begin
      case (32'(i_paddr))
        LPARA_CTRL: w_decode_err = o_job_req | (w_start_bit & ~(w_job_ready & w_cfg_valid));
        LPARA_CFG, LPARA_POLY, LPARA_INIT, LPARA_XOR_OUT,
        LPARA_LEN_LO, LPARA_LEN_HI: w_decode_err = o_job_req;
        LPARA_DATA: w_decode_err = ~w_data_legal;
        LPARA_IRQ_EN, LPARA_IRQ_STS: w_decode_err = 1'b0;
        default: w_decode_err = 1'b1;
      endcase
    end else begin
      case (32'(i_paddr))
        LPARA_VERSION: o_prdata = i_version;
        LPARA_CTRL: o_prdata[1] = reg_sw_dma;
        LPARA_CFG: o_prdata = reg_cfg;
        LPARA_POLY: o_prdata = reg_poly;
        LPARA_INIT: o_prdata = reg_init;
        LPARA_XOR_OUT: o_prdata = reg_xor;
        LPARA_LEN_LO: o_prdata = reg_len[31:0];
        LPARA_LEN_HI: o_prdata = reg_len[63:32];
        LPARA_RESULT: o_prdata = reg_result;
        LPARA_STS: o_prdata[3:0] = {w_job_ready, reg_result_valid,
                                      i_rst_n_bus & i_fifo_full, o_job_req};
        LPARA_IRQ_EN: o_prdata[1:0] = reg_irq_en;
        LPARA_IRQ_STS: o_prdata[1:0] = reg_irq_sts;
        LPARA_FIFO_CAPACITY: o_prdata[15:0] = PARA_FIFO_DEPTH[15:0];
        default: w_decode_err = 1'b1;
      endcase
    end
  end

  // Return APB status and stall only legal payload writes to a full FIFO.
  assign o_pready = w_access & (~i_pwrite | (32'(i_paddr) != LPARA_DATA) |
                                 w_decode_err | ~i_fifo_full);
  // Qualify the read/write error with bus completion.
  assign o_pslverr = o_pready & w_decode_err;
  assign w_wr = i_pwrite & o_pready & ~o_pslverr;
  assign w_start = w_wr & (32'(i_paddr) == LPARA_CTRL) & w_start_bit;
  assign o_fifo_wr = w_wr & (32'(i_paddr) == LPARA_DATA);
  assign o_fifo_data = {reg_remaining <= 64'(LPARA_BEAT_BYTES), w_byte_count, i_pwdata};
  assign w_wr_mask = {{LPARA_BYTE_BITS{i_pstrb[3]}}, {LPARA_BYTE_BITS{i_pstrb[2]}}, {LPARA_BYTE_BITS{i_pstrb[1]}}, {LPARA_BYTE_BITS{i_pstrb[0]}}};
  assign w_irq_clear = (w_wr & (32'(i_paddr) == LPARA_IRQ_STS) & i_pstrb[0]) ?
                        i_pwdata[1:0] : 2'b00;
  // Publish interrupt status and the staged command in the bus domain.
  assign o_irq = |(reg_irq_sts & reg_irq_en);
  assign o_job_req = reg_job_req;
  assign o_job_cfg = {reg_cfg[5:0], reg_cfg[8], reg_cfg[9], reg_poly, reg_init, reg_xor};

  // Close the credit only after the successful DATA beat and the complete ACK handshake.
  assign w_dma_issue = o_job_req & reg_job_dma & (reg_remaining != 64'd0) &
                       ~reg_dma_credit & ~i_fifo_full & ~i_dma_ack;
  // Retire the credit only after both handshakes are complete.
  assign w_dma_retire = reg_dma_credit & reg_dma_ack_seen & reg_dma_data_seen & ~i_dma_ack;
  assign o_dma_req = reg_dma_credit & ~reg_dma_ack_seen;
  // Publish DONE only after core completion and retirement of the last DMA credit.
  assign w_job_done = o_job_req & i_job_ack & (reg_remaining == 64'd0) & ~reg_dma_credit;

  // Apply APB byte masks to writable configuration registers.
  always_ff @(posedge i_clk_bus, negedge i_rst_n_bus) begin : p_ff_csr
    if (!i_rst_n_bus) begin
      reg_cfg <= LPARA_INIT_CFG;
      reg_poly <= LPARA_INIT_POLY;
      reg_init <= '0;
      reg_xor <= '0;
      reg_len <= '0;
      reg_sw_dma <= 1'b0;
      reg_irq_en <= '0;
    end else if (w_wr) begin
      case (32'(i_paddr))
        LPARA_CTRL: begin
          if (i_pstrb[0]) begin
            reg_sw_dma <= i_pwdata[1];
          end
        end
        LPARA_CFG: reg_cfg <= ((reg_cfg & ~w_wr_mask) | (i_pwdata & w_wr_mask)) &
                              LPARA_CFG_MASK;
        LPARA_POLY: reg_poly <= (reg_poly & ~w_wr_mask) | (i_pwdata & w_wr_mask);
        LPARA_INIT: reg_init <= (reg_init & ~w_wr_mask) | (i_pwdata & w_wr_mask);
        LPARA_XOR_OUT: reg_xor <= (reg_xor & ~w_wr_mask) | (i_pwdata & w_wr_mask);
        LPARA_LEN_LO: reg_len[31:0] <= (reg_len[31:0] & ~w_wr_mask) |
                                            (i_pwdata & w_wr_mask);
        LPARA_LEN_HI: reg_len[63:32] <= (reg_len[63:32] & ~w_wr_mask) |
                                             (i_pwdata & w_wr_mask);
        LPARA_IRQ_EN: begin
          if (i_pstrb[0]) begin
            reg_irq_en <= i_pwdata[1:0];
          end
        end
        default: ;
      endcase
    end
  end

  // Track the job lifecycle and capture the completed CRC.
  always_ff @(posedge i_clk_bus, negedge i_rst_n_bus) begin : p_ff_job
    if (!i_rst_n_bus) begin
      reg_job_req <= 1'b0;
      reg_job_dma <= 1'b0;
      reg_remaining <= '0;
      reg_result <= '0;
      reg_result_valid <= 1'b0;
      reg_irq_sts <= '0;
    end else begin
      reg_irq_sts <= (reg_irq_sts & ~w_irq_clear) | {o_pslverr, w_job_done};
      casez ({w_start, w_job_done, o_fifo_wr})
        3'b1??: begin
          reg_job_req <= 1'b1;
          reg_job_dma <= i_pwdata[1];
          reg_remaining <= reg_len;
          reg_result_valid <= 1'b0;
        end
        3'b01?: begin
          reg_job_req <= 1'b0;
          reg_result <= i_job_result;
          reg_result_valid <= 1'b1;
        end
        3'b001: reg_remaining <= reg_remaining - 64'(w_byte_count);
        default: ;
      endcase
    end
  end

  // Track each DMA credit until both the payload write and ACK have occurred.
  always_ff @(posedge i_clk_bus, negedge i_rst_n_bus) begin : p_ff_dma
    if (!i_rst_n_bus) begin
      reg_dma_credit <= 1'b0;
      reg_dma_ack_seen <= 1'b0;
      reg_dma_data_seen <= 1'b0;
    end else begin
      casez ({w_dma_issue, w_dma_retire, reg_dma_credit})
        3'b1??: begin
          reg_dma_credit <= 1'b1;
          reg_dma_ack_seen <= 1'b0;
          reg_dma_data_seen <= 1'b0;
        end
        3'b01?: reg_dma_credit <= 1'b0;
        3'b001: begin
          reg_dma_ack_seen <= reg_dma_ack_seen | i_dma_ack;
          reg_dma_data_seen <= reg_dma_data_seen | o_fifo_wr;
        end
        default: ;
      endcase
    end
  end
endmodule
