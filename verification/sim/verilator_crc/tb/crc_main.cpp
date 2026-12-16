// AI-generated block verification harness. Contract: VLSIT-CRC-SPEC 0.1 §§6–10.
// Testcase: t_crc_duplex, t_crc_options, t_crc_reset. Risk priority: high.
// Config: all methods, legal width/option matrix. Protocol flow: reset, accept beats,
// alternate opposite-channel stalls, check resulting CRC and compare decision, then drain.
// Reset flow: idle, non-final processing, pending result with peer active, then a fresh frame.
// Checks: accepted framing, CRC, latency, comparison, input stable, output stable,
// pending blocks own channel, peer progress, reset handling and final prefix legality.
// Oracle: independent polynomial-division vectors and the timing table (§10.4).
// Defects targeted: wrong recurrence/finalization, premature completion, leaked state or stalls.
// Replay: python scripts/run_crc.py --config M2 --case t_crc_duplex --seed 20261025
// Waveform: first-seed diagnostic window in runs/<run>/M2/t_crc_duplex/<seed>/trace.vcd.

#include "Vcrc.h"
#include "config.h"
#include "verilated_cov.h"
#include "verilated_vcd_c.h"

#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <memory>
#include <set>
#include <stdexcept>
#include <string>
#include <string_view>
#include <type_traits>
#include <utility>
#include <vector>

using Word = std::array<uint32_t, 8>;

struct Beat {
    Word data{};
    uint32_t keep = 0;
    unsigned valid_bits = 0;
};

struct Frame {
    std::vector<Beat> beats;
    uint32_t expected = 0;
    uint32_t reference = 0;
    bool complete = true;
};

struct Inputs {
    Word data{};
    uint32_t keep = 0;
    uint32_t reference = 0;
    bool valid = false;
    bool last = false;
    bool result_ready = true;
};

struct Outputs {
    bool ready;
    bool valid;
    uint32_t value;
};

std::vector<Frame> read_vectors(const char* path) {
    std::ifstream file(path);
    std::vector<Frame> frames;
    size_t count;
    Frame frame;
    while (file >> std::dec >> count >> std::hex >> frame.expected >> frame.reference) {
        if (count == 0 || count > 8192) throw std::runtime_error("invalid frame size");
        frame.beats.resize(count);
        for (auto& beat : frame.beats) {
            file >> std::hex >> beat.keep >> std::dec >> beat.valid_bits >> std::hex;
            for (auto& word : beat.data) file >> word;
            if (!file) throw std::runtime_error("truncated beat");
        }
        frames.push_back(std::move(frame));
        frame = Frame{};
    }
    if (!file.eof() || frames.size() < 4) throw std::runtime_error("invalid vector input");
    return frames;
}

template <typename Port>
void drive_word(Port& port, const Word& data) {
    if constexpr (std::is_integral_v<Port>) {
        port = static_cast<Port>(uint64_t(data[0]) | (uint64_t(data[1]) << 32));
    } else {
        for (unsigned idx = 0; idx < (cfg_data_width + 31) / 32; ++idx) port[idx] = data[idx];
    }
}

unsigned result_latency(unsigned last_beat_bits) {
    switch (cfg_method) {
    case 0: return cfg_crc_width;
    case 1: return last_beat_bits + cfg_crc_width;
    case 3: return (last_beat_bits + cfg_chunk - 1) / cfg_chunk + 1;
    default: return 1;
    }
}

class CrcChecks {
    static constexpr uint64_t none = std::numeric_limits<uint64_t>::max();
    std::array<uint64_t, 2> due_{none, none};
    std::array<uint32_t, 2> expected_{};
    std::array<Inputs, 2> prior_inputs_{};
    std::array<bool, 2> prior_input_stall_{};
    uint64_t checked_ = 0;
    std::set<std::string> bins_;
    std::string_view fault_;
    bool mutated_ = false;

public:
    explicit CrcChecks(std::string_view fault) : fault_(fault) {}

    void check(bool pass, std::string_view id, unsigned channel, uint64_t cycle,
               uint64_t expected = 0, uint64_t actual = 0) {
        if (!pass) {
            throw std::runtime_error("FAIL " + std::string(id) + " channel=" +
                std::to_string(channel) + " cycle=" + std::to_string(cycle) +
                " expected=" + std::to_string(expected) + " actual=" + std::to_string(actual));
        }
        ++checked_;
    }

    void bin(const std::string& id) { bins_.insert(id); }

    void reset(const std::array<Outputs, 2>& after, uint64_t cycle) {
        for (unsigned c = 0; c < 2; ++c) {
            check(!after[c].valid && after[c].value == 0 && !after[c].ready,
                  "a_sampled_reset", c, cycle);
            due_[c] = none;
            prior_input_stall_[c] = false;
        }
    }

    void observe(unsigned c, uint64_t cycle, const Inputs& input, const Outputs& before,
                 Outputs after, const Frame* frame, const Beat* beat, bool peer_stalled) {
        if (prior_input_stall_[c]) {
            const auto& prior = prior_inputs_[c];
            check(input.valid && prior.data == input.data && prior.keep == input.keep &&
                  prior.last == input.last && prior.reference == input.reference,
                  "a_input_holds", c, cycle);
        }
        prior_inputs_[c] = input;
        prior_input_stall_[c] = input.valid && !before.ready;
        if (prior_input_stall_[c] && input.last) bin("stalled_final_" + std::to_string(c));

        if (before.valid) {
            check(!before.ready, "a_pending_blocks", c, cycle);
            if (!input.result_ready) {
                if (fault_ == "stall" && !mutated_) {
                    after.value ^= 1;
                    mutated_ = true;
                }
                check(after.valid && before.value == after.value, "a_result_holds", c, cycle,
                      before.value, after.value);
                bin("result_hold_" + std::to_string(c));
            } else {
                check(due_[c] != none && !after.valid, "a_no_early_or_duplicate", c, cycle);
                due_[c] = none;
                bin("result_retire_" + std::to_string(c));
                if (peer_stalled) bin("peer_progress_" + std::to_string(c));
            }
        }
        if (input.valid && before.ready) {
            check(frame && beat && due_[c] == none, "chk_framing", c, cycle);
            constexpr unsigned lanes = cfg_data_width == 1 ? 1 : cfg_data_width / 8;
            const unsigned valid = cfg_data_width == 1 ? 1 : beat->valid_bits / 8;
            const uint32_t mask = uint32_t(((uint64_t{1} << valid) - 1) << (lanes - valid));
            check(valid > 0 && valid <= lanes && input.keep == mask &&
                  (input.last || valid == lanes), "chk_lane_order", c, cycle, mask, input.keep);
            if (input.last) {
                expected_[c] = c == 0 ? frame->expected : uint32_t(frame->expected == input.reference);
                due_[c] = cycle + result_latency(beat->valid_bits);
                bin("prefix_" + std::to_string(c) + "_" + std::to_string(valid));
                bin(std::string(frame->beats.size() == 1 ? "one_beat_" : "multi_beat_") +
                    std::to_string(c));
            }
        }
        if (!before.valid) {
            bool scheduled = due_[c] == cycle;
            if (fault_ == "missing" && !mutated_ && scheduled) {
                after.valid = false;
                mutated_ = true;
            }
            check(after.valid == scheduled, "chk_latency", c, cycle, scheduled, after.valid);
            if (scheduled) {
                if (!mutated_ && ((fault_ == "crc" && c == 0) || (fault_ == "compare" && c == 1))) {
                    after.value ^= 1;
                    mutated_ = true;
                }
                check(after.value == expected_[c], c == 0 ? "chk_crc" : "chk_compare", c,
                      cycle, expected_[c], after.value);
                bin(c == 0 ? "crc" : expected_[c] ? "match" : "mismatch");
            }
        }
    }

    void finish(uint64_t cycle) {
        for (unsigned c = 0; c < 2; ++c) check(due_[c] == none, "chk_empty_scoreboard", c, cycle);
        for (const auto& id : bins_) std::cout << "BIN " << id << '\n';
        std::cout << "PASS checks=" << checked_ << " cycles=" << cycle << '\n';
    }
};

class CrcDriver {
    VerilatedContext context_;
    Vcrc dut_{&context_};
    std::unique_ptr<VerilatedVcdC> trace_;
    uint64_t cycle_ = 0;

    std::array<Outputs, 2> sample() const {
        return {{{bool(dut_.o_gen_data_ready), bool(dut_.o_gen_crc_valid), dut_.o_gen_crc},
                 {bool(dut_.o_check_data_ready), bool(dut_.o_check_crc_valid), dut_.o_check_pass}}};
    }

    void evaluate(bool clk) {
        dut_.i_clk_crc = clk;
        dut_.eval();
        if (trace_ && cycle_ <= 2048) trace_->dump(context_.time());
        context_.timeInc(5);
    }

    void drive(const std::array<Inputs, 2>& in, bool reset_n) {
        dut_.i_rst_n_crc = reset_n;
        drive_word(dut_.i_gen_data, in[0].data);
        dut_.i_gen_keep = in[0].keep;
        dut_.i_gen_valid = in[0].valid;
        dut_.i_gen_last = in[0].last;
        dut_.i_gen_crc_ready = in[0].result_ready;
        drive_word(dut_.i_check_data, in[1].data);
        dut_.i_check_keep = in[1].keep;
        dut_.i_check_valid = in[1].valid;
        dut_.i_check_last = in[1].last;
        dut_.i_check_crc = in[1].reference;
        dut_.i_check_crc_ready = in[1].result_ready;
    }

    struct Stream {
        std::vector<Frame> frames;
        size_t tx_frame = 0;
        size_t tx_beat = 0;
        size_t retired = 0;
        size_t planned_results = 0;

        explicit Stream(const std::vector<Frame>& input) : frames(input) {
            for (const auto& frame : frames) planned_results += frame.complete;
        }

        Inputs present(uint64_t cycle, bool ready, unsigned c) const {
            Inputs in;
            in.result_ready = ready;
            in.reference = uint32_t(cycle * 0x9E3779B9u);
            in.data.fill(cycle % 2 ? 0u : ~uint32_t{0});
            if (tx_frame < frames.size()) {
                const auto& frame = frames[tx_frame];
                const auto& beat = frame.beats[tx_beat];
                in.data = beat.data;
                in.keep = beat.keep;
                in.valid = true;
                in.last = frame.complete && tx_beat + 1 == frame.beats.size();
                in.reference = in.last ? frame.reference : ~uint32_t{0};
            }
            if (c == 0) in.reference = 0;
            return in;
        }

        void accepted() {
            if (++tx_beat == frames[tx_frame].beats.size()) {
                ++tx_frame;
                tx_beat = 0;
            }
        }

        bool done() const { return tx_frame == frames.size() && retired == planned_results; }
    };

public:
    CrcChecks checks;

    CrcDriver(const char* path, std::string_view fault) : checks(fault) {
        if (std::string_view(path) != "-") {
            context_.traceEverOn(true);
            trace_ = std::make_unique<VerilatedVcdC>();
            dut_.trace(trace_.get(), 1);
            trace_->open(path);
        }
    }

    void reset(const std::string& phase) {
        drive({}, false);
        evaluate(false);
        evaluate(true);
        checks.reset(sample(), cycle_++);
        checks.bin("reset_" + phase);
    }

    void transfer(const std::vector<Frame>& gen, const std::vector<Frame>& chk,
                  int stall = -1, bool reset_pending = false) {
        std::array<Stream, 2> stream{Stream(gen), Stream(chk)};
        const uint64_t timeout = cycle_ + 800000;
        unsigned drain = 0;
        while (drain < 3) {
            std::array<Inputs, 2> in;
            for (unsigned c = 0; c < 2; ++c) {
                bool ready = int(c) != stall || (!reset_pending && stream[1-c].done());
                in[c] = stream[c].present(cycle_, ready, c);
            }
            drive(in, true);
            evaluate(false);
            const auto before = sample();
            evaluate(true);
            const auto after = sample();
            for (unsigned c = 0; c < 2; ++c) {
                const auto* frame = in[c].valid ? &stream[c].frames[stream[c].tx_frame] : nullptr;
                const auto* beat = frame ? &frame->beats[stream[c].tx_beat] : nullptr;
                checks.observe(c, cycle_, in[c], before[c], after[c], frame, beat,
                               before[1-c].valid && !in[1-c].result_ready);
                if (in[c].valid && before[c].ready) stream[c].accepted();
                if (before[c].valid && in[c].result_ready) ++stream[c].retired;
            }
            ++cycle_;
            checks.check(cycle_ < timeout, "watchdog", 0, cycle_);
            if (reset_pending && after[stall].valid && before[stall].valid && stream[1-stall].done()) {
                reset(stall == 0 ? "gen_pending" : "check_pending");
                return;
            }
            drain = stream[0].done() && stream[1].done() ? drain + 1 : 0;
        }
        checks.check(!reset_pending, "reset_pending_unreached", 0, cycle_);
    }

    void finish(const char* file) {
        checks.finish(cycle_);
        dut_.final();
        if (trace_) trace_->close();
        context_.coveragep()->write(file);
    }
};

int main(int argc, char** argv) {
    if (argc != 7) {
        std::cerr << "usage: sim VECTORS SEED TRACE COVERAGE CASE FAULT\n";
        return 2;
    }
    try {
        const auto frames = read_vectors(argv[1]);
        const std::string_view testcase = argv[5];
        std::cout << "SEED=" << argv[2] << " METHOD=" << cfg_method << " CASE=" << testcase << '\n';
        CrcDriver driver(argv[3], argv[6]);
        driver.reset("idle");
        if (testcase == "t_crc_reset") {
            Frame partial = frames.back();
            partial.beats.resize(1);
            partial.complete = false;
            driver.transfer({partial}, {partial});
            driver.reset("active");
            driver.transfer({frames[0]}, {partial}, 0, true);
            driver.transfer({partial}, {frames[1]}, 1, true);
            driver.transfer({frames[0], frames[1]}, {frames[0], frames[1]});
            driver.checks.bin("post_reset_init");
        } else if (testcase == "t_crc_duplex" || testcase == "t_crc_options") {
            const std::vector<Frame> first{frames[0], frames[1]};
            driver.transfer(first, first, 0);
            driver.transfer(first, first, 1);
            driver.transfer(frames, frames);
        } else {
            throw std::runtime_error("unknown testcase");
        }
        driver.finish(argv[4]);
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
