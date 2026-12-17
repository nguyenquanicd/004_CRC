// APB4 completer, CRC job, DMA credit, IRQ and dual-clock integration checks.
// CRC expectations are generated independently by the Python regression runner.
#include "Vcrc_apb4.h"
#include "Vcrc_apb4___024root.h"
#include "verilated.h"

#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
enum Address : uint16_t {
    VERSION = 0x00, CTRL = 0x04, CFG = 0x08, POLY = 0x0c, INIT = 0x10, XOR_OUT = 0x14,
    LENGTH_LO = 0x18, LENGTH_HI = 0x1c, DATA = 0x20, RESULT = 0x24, STATUS = 0x28,
    IRQ_ENABLE = 0x2c, IRQ_STATUS = 0x30, FIFO_CAPACITY = 0x34
};

void require(bool condition, const char* reason) {
    if (!condition) throw std::runtime_error(reason);
}

struct Job {
    unsigned width;
    bool ref_in, ref_out;
    uint32_t poly, init, out_xor, crc;
    std::vector<uint8_t> bytes;
};

std::vector<Job> read_jobs(const char* path) {
    std::ifstream input(path);
    std::vector<Job> jobs;
    Job job;
    std::string payload;
    while (input >> std::dec >> job.width >> job.ref_in >> job.ref_out >>
           std::hex >> job.poly >> job.init >> job.out_xor >> job.crc >> payload) {
        require(!payload.empty() && payload.size() % 2 == 0, "invalid payload vector");
        job.bytes.clear();
        for (size_t i = 0; i < payload.size(); i += 2) {
            job.bytes.push_back(static_cast<uint8_t>(std::stoul(payload.substr(i, 2), nullptr, 16)));
        }
        jobs.push_back(job);
    }
    require(input.eof() && jobs.size() >= 9, "missing or malformed vectors");
    return jobs;
}

struct Response {
    uint32_t data;
    bool error;
};

class Bench {
    VerilatedContext context_;
    uint64_t tick_ = 0;
    const unsigned bus_half_, core_half_;
    const unsigned core_phase_;
    const unsigned depth_;

    bool completion_edge() const {
        // Observe the BUS commit condition to prove overlap with an APB W1C.
        return dut.rootp->m_crc_apb4__DOT__u_bus__DOT__w_job_done;
    }

    void settle() { dut.eval(); }

    void tick() {
        if (tick_ % bus_half_ == 0) dut.i_pclk = !dut.i_pclk;
        if (tick_ >= core_phase_ && (tick_ - core_phase_) % core_half_ == 0)
            dut.i_clk_core = !dut.i_clk_core;
        settle();
        context_.timeInc(1);
        ++tick_;
    }

    void before_bus_rise() {
        while (dut.i_pclk || tick_ % bus_half_ != 0) tick();
        settle();
    }

public:
    Vcrc_apb4 dut{&context_};
    unsigned wait_cycles = 0;
    unsigned done_clear_overlap = 0;

    Bench(int argc, char** argv, unsigned depth, unsigned bus_half, unsigned core_half,
          unsigned phase)
        : bus_half_(bus_half), core_half_(core_half), core_phase_(phase), depth_(depth) {
        context_.commandArgs(argc, argv);
        dut.i_pclk = dut.i_clk_core = dut.i_preset_n = 0;
        dut.i_psel = dut.i_penable = dut.i_pwrite = dut.i_dma_ack = 0;
        dut.i_paddr = dut.i_pwdata = dut.i_pstrb = dut.i_pprot = 0;
        settle();
    }

    void cycle() {
        before_bus_rise();
        tick();
    }

    Response transfer(uint16_t addr, bool write, uint32_t data = 0, unsigned mask = 0,
                      bool ack_on_access = false) {
        dut.i_paddr = addr;
        dut.i_pwrite = write;
        dut.i_pwdata = data;
        dut.i_pstrb = mask;
        dut.i_pprot = addr & 7;
        dut.i_psel = 1;
        dut.i_penable = 0;
        before_bus_rise();
        require(!dut.o_pslverr, "PSLVERR asserted in SETUP");
        tick();
        dut.i_penable = 1;
        if (ack_on_access) dut.i_dma_ack = 1;
        for (unsigned i = 0; i < 20000; ++i) {
            before_bus_rise();
            const Response response{dut.o_prdata, bool(dut.o_pslverr)};
            if (dut.o_pready) {
                if (write && addr == IRQ_STATUS && (data & mask & 1) && completion_edge()) {
                    ++done_clear_overlap;
                    tick();
                    require(dut.o_irq, "DONE must win over simultaneous clear");
                } else {
                    tick();
                }
                dut.i_psel = dut.i_penable = 0;
                settle();
                return response;
            }
            require(!response.error, "PSLVERR asserted during wait");
            ++wait_cycles;
            tick();
        }
        throw std::runtime_error("APB transfer watchdog");
    }

    uint32_t read(uint16_t addr) {
        const auto response = transfer(addr, false);
        require(!response.error, "unexpected APB read error");
        return response.data;
    }

    void write(uint16_t addr, uint32_t value, unsigned mask = 0xf) {
        require(!transfer(addr, true, value, mask).error, "unexpected APB write error");
    }

    void reject(uint16_t addr, uint32_t value, unsigned mask = 0xf) {
        require(transfer(addr, true, value, mask).error, "invalid APB write accepted");
    }

    void wait_status(unsigned mask, unsigned value) {
        for (unsigned i = 0; i < 20000; ++i) {
            if ((read(STATUS) & mask) == value) return;
        }
        throw std::runtime_error("STATUS watchdog");
    }

    void wait_request(bool value) {
        for (unsigned i = 0; i < 20000; ++i) {
            if (bool(dut.o_dma_req) == value) return;
            cycle();
        }
        throw std::runtime_error("DMA request watchdog");
    }

    void reset() {
        dut.i_preset_n = 0;
        dut.i_psel = dut.i_penable = dut.i_dma_ack = 0;
        for (unsigned i = 0; i < 3 * (core_half_ + bus_half_); ++i) cycle();
        require(!dut.o_irq && !dut.o_dma_req, "reset outputs");
        dut.i_preset_n = 1;
        for (unsigned i = 0; i < 6; ++i) cycle();
        wait_status(0xd, 8);
    }

    void registers() {
        require(read(VERSION) == 0x00010001 && read(FIFO_CAPACITY) == depth_, "version or capacity");
        require(read(CFG) == 8 && read(POLY) == 7, "CRC configuration reset");
        require((read(INIT) | read(XOR_OUT) | read(LENGTH_LO) | read(LENGTH_HI) |
                 read(RESULT) | read(CTRL) | read(IRQ_ENABLE) | read(IRQ_STATUS)) == 0,
                "nonzero CSR reset state");
        write(INIT, 0x11223344);
        write(INIT, 0xaabbccdd, 0x5);
        require(read(INIT) == 0x11bb33dd, "PSTRB merge");
        write(INIT, 0);
        reject(CTRL, 1);  // Zero length.
        reject(VERSION, 1);
        reject(DATA + 1, 0);
        require(transfer(DATA, false).error && transfer(0x40, false).error, "unmapped or write-only read");
        require(!dut.o_irq && read(IRQ_STATUS) == 2, "masked sticky ERROR");
        write(IRQ_ENABLE, 2);
        require(dut.o_irq, "ERROR interrupt enable");
        write(IRQ_STATUS, 2, 2);
        require(dut.o_irq, "W1C ignored PSTRB");
        write(IRQ_STATUS, 2, 1);
        require(!dut.o_irq, "ERROR W1C failed");
        write(LENGTH_LO, 1);
        write(POLY, 6);
        reject(CTRL, 1);
        require((read(STATUS) & 1) == 0, "invalid start changed BUSY");
        write(IRQ_STATUS, 2);
        write(POLY, 7);
    }

    void begin(const Job& job, bool dma, uint64_t bytes) {
        wait_status(8, 8);
        write(IRQ_STATUS, 3);
        write(IRQ_ENABLE, 3);
        write(CFG, job.width | (unsigned(job.ref_in) << 8) | (unsigned(job.ref_out) << 9));
        write(POLY, job.poly);
        write(INIT, job.init);
        write(XOR_OUT, job.out_xor);
        write(LENGTH_LO, static_cast<uint32_t>(bytes));
        write(LENGTH_HI, static_cast<uint32_t>(bytes >> 32));
        write(CTRL, dma ? 3 : 1, 1);
        require((read(STATUS) & 5) == 1, "accepted START did not invalidate prior result");
    }

    static uint32_t pack(const Job& job, size_t offset) {
        uint32_t data = 0xa6db84fe;
        const size_t lanes = std::min<size_t>(4, job.bytes.size() - offset);
        for (size_t i = 0; i < lanes; ++i) {
            data = (data & ~(0xffu << (8*i))) | (uint32_t(job.bytes[offset+i]) << (8*i));
        }
        return data;
    }

    void check_result(const Job& job) {
        wait_status(5, 4);
        const uint32_t actual = read(RESULT);
        if (actual != job.crc) {
            std::cerr << "width=" << job.width << " length=" << job.bytes.size()
                      << std::hex << " expected=" << job.crc << " got=" << actual << std::dec << '\n';
            throw std::runtime_error("CRC mismatch");
        }
        require(read(IRQ_STATUS) == 1 && dut.o_irq, "missing DONE interrupt");
        write(IRQ_STATUS, 1);
        require(!dut.o_irq, "DONE W1C failed");
    }

    void cpu_job(const Job& job, bool padded, bool negative) {
        begin(job, false, job.bytes.size());
        if (negative) {
            reject(CFG, 16);
            reject(CTRL, 1);
            reject(DATA, 0, 5);
            require(read(IRQ_STATUS) == 2, "input errors did not latch");
            write(IRQ_STATUS, 2);
        }
        for (size_t i = 0; i < job.bytes.size(); i += 4) {
            const unsigned count = static_cast<unsigned>(std::min<size_t>(4, job.bytes.size() - i));
            write(DATA, pack(job, i), padded ? 15 : (1u << count) - 1);
            require(!dut.o_dma_req, "DMA request in CPU mode");
        }
        check_result(job);
        reject(DATA, 0);
        write(IRQ_STATUS, 2);
    }

    void dma_beat(uint32_t data, unsigned mask, unsigned order, bool final) {
        wait_request(true);
        if (order == 0) {
            write(DATA, data, mask);
            if (final) {
                for (unsigned i = 0; i < 40; ++i) cycle();
                require(dut.o_dma_req && !dut.o_irq && (read(STATUS) & 5) == 1,
                        "DONE published before final DMA ACK");
            }
            dut.i_dma_ack = 1;
        } else if (order == 1) {
            dut.i_dma_ack = 1;
            wait_request(false);
            dut.i_dma_ack = 0;
            for (unsigned i = 0; i < 3; ++i) cycle();
            require(!dut.o_dma_req, "credit reused before DATA");
            write(DATA, data, mask);
            return;
        } else {
            require(!transfer(DATA, true, data, mask, true).error, "DMA concurrent beat error");
        }
        cycle();
        wait_request(false);
        if (final) {
            for (unsigned i = 0; i < 7; ++i) cycle();
            require(!dut.o_irq, "DONE published while final ACK remained high");
        }
        dut.i_dma_ack = 0;
    }

    void dma_job(const Job& job) {
        begin(job, true, job.bytes.size());
        for (size_t i = 0; i < job.bytes.size(); i += 4) {
            const unsigned count = static_cast<unsigned>(std::min<size_t>(4, job.bytes.size() - i));
            const bool final = i + 4 >= job.bytes.size();
            dma_beat(pack(job, i), (1u << count) - 1, final ? 0 : (i / 4) % 3, final);
        }
        check_result(job);
        require(!dut.o_dma_req, "DMA request after completion");
    }

    void reset_mid_dma(const Job& job) {
        begin(job, true, 0x1'0000'0001ull);
        require(read(LENGTH_HI) == 1, "length high CSR read");
        dma_beat(0x11223344, 15, 1, false);
        wait_request(true);
        require((read(STATUS) & 5) == 1 && !dut.o_irq, "CRC length folded to a 32-bit count");
        reset();
        require(read(LENGTH_HI) == 0 && read(IRQ_STATUS) == 0, "reset job registers");
        cpu_job(job, true, false);
    }

    void irq_priority(const Job& short_job) {
        for (unsigned attempt = 0; attempt < 24 && done_clear_overlap == 0; ++attempt) {
            begin(short_job, false, short_job.bytes.size());
            write(DATA, pack(short_job, 0), 15);
            for (unsigned gap = 0; gap < attempt % 3; ++gap) cycle();
            for (unsigned i = 0; i < 28 && done_clear_overlap == 0; ++i) write(IRQ_STATUS, 1);
            wait_status(5, 4);
        }
        require(done_clear_overlap > 0, "DONE/W1C overlap was never exercised");
    }
};
}  // namespace

int main(int argc, char** argv) {
    if (argc < 6) return 2;
    const char* testcase = "apb4_register_contract";
    try {
        const auto jobs = read_jobs(argv[1]);
        const unsigned depth = std::stoul(argv[2]);
        const unsigned bus_half = std::stoul(argv[3]), core_half = std::stoul(argv[4]);
        Bench bench(argc, argv, depth, bus_half, core_half, std::stoul(argv[5]));
        bench.reset();
        bench.registers();
        std::cout << "TB_RESULT: PASS " << testcase << '\n';

        testcase = "apb4_crc_profiles";
        for (size_t i = 0; i + 1 < jobs.size(); ++i) bench.cpu_job(jobs[i], i % 2, i == 0);
        bench.cpu_job(jobs.back(), true, false);
        if (bus_half < core_half) require(bench.wait_cycles > 0, "no APB FIFO backpressure observed");
        std::cout << "TB_RESULT: PASS " << testcase << " wait_cycles=" << bench.wait_cycles << '\n';

        testcase = "apb4_dma_long";
        bench.dma_job(jobs.back());
        std::cout << "TB_RESULT: PASS " << testcase << " bytes=" << jobs.back().bytes.size() << '\n';

        testcase = "apb4_cdc_irq_reset";
        bench.reset_mid_dma(jobs.front());
        bench.irq_priority(jobs.front());
        std::cout << "TB_RESULT: PASS " << testcase << " w1c_overlaps=" << bench.done_clear_overlap << '\n';
        bench.dut.final();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "TB_RESULT: FAIL " << testcase << ' ' << error.what() << '\n';
        return 1;
    }
}
