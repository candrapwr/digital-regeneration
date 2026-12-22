// V13 experiment. The Python driver supplies native uint32 files in a private
// working directory. No arguments builds the receiver's rank-to-pair table.
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using U = std::uint32_t;
using Words = std::vector<U>;
constexpr U MASK = 63 * (1 + 128 + 128*128 + 128*128*128);
constexpr U N = 1 << 24;

// Same seven-bit lanes as drt_v10d.keys. Remove the carry bits after addition.
static U dense(U k) {
    return (k & 63) | ((k >> 1) & (63 << 6)) |
           ((k >> 2) & (63 << 12)) | ((k >> 3) & (63 << 18));
}
static U rotate1(U x) { return ((x << 7) & MASK) | (x >> 21); }

static Words readv(const std::string &path) {
    std::ifstream in(path, std::ios::binary | std::ios::ate);
    if (!in || in.tellg() % 4) throw std::runtime_error(path);
    Words v(in.tellg()/4);
    in.seekg(0);
    if (!in.read(reinterpret_cast<char*>(v.data()), v.size()*4))
        throw std::runtime_error("Read failed");
    return v;
}

static void writev(const std::string &path, const Words &v) {
    std::ofstream out(path, std::ios::binary);
    if (!out.write(reinterpret_cast<const char*>(v.data()), v.size()*4))
        throw std::runtime_error(path);
}

int main(int argc, char **argv) try {
    auto a = readv("left"), b = readv("right");
    if (a.size() != 32768 || b.size() != 16384)
        throw std::runtime_error("Need 32768 distinct A and 16384 distinct B blocks");
    const bool sender = argc > 1;
    std::vector<Words> bins(4096), group(4096);
    for (U j = 0; j < b.size(); ++j) bins[dense(b[j]) >> 12].push_back(j);
    Words offsets(N+1), pairs, rank(N, ~0u), order;
    if (sender) pairs.reserve(1u << 29);
    std::vector<std::uint64_t> chosen(1u << 23);

    // Group by the top two output symbols. Within each bucket visit pairs
    // in A-major, B-minor order and mark the first pair for each output.
    for (U h = 0; h < 4096; ++h) {
        for (U i = 0; i < a.size(); ++i) {
            U hi = (((h & 63) - ((a[i] >> 14) & 63)) & 63) |
                   ((((h >> 6) - (a[i] >> 21)) & 63) << 6);
            for (U j : bins[hi])
                group[dense(a[i]+b[j]) & 4095].push_back((i << 14) | j);
        }
        for (U lo = 0; lo < 4096; ++lo) {
            auto &g = group[lo];
            offsets[(h << 12) | lo] = pairs.size();
            if (g.empty()) continue;
            U p = g.front();
            chosen[p >> 6] |= std::uint64_t(1) << (p & 63);
            if (sender) pairs.insert(pairs.end(), g.begin(), g.end());
            g.clear();
        }
    }
    offsets[N] = pairs.size();
    // Sort by pair index, independently of the order of the targets.
    for (U i = 0; i < chosen.size(); ++i) {
        auto bits = chosen[i];
        while (bits) {
            U p = (i << 6) | std::countr_zero(bits);
            bits &= bits-1;
            U key = dense(a[p >> 14] + b[p & 16383]);
            if (rank[key] != ~0u) throw std::runtime_error("Duplicate output");
            rank[key] = order.size();
            order.push_back(p);
        }
    }
    std::cerr << "Available ranks " << order.size() << " of " << N << '\n';
    if (!sender) {
        writev("order", order);
        return 0;
    }
    if (pairs.size() != (1u << 29)) throw std::runtime_error("Pair count");
    for (int arg = 1; arg < argc; ++arg) {
        std::string name = argv[arg];
        Words t = readv(name+".keys"), ids, spans;
        ids.reserve(t.size());
        for (U v : t) {
            U r = rank[dense(v)];
            if (r == ~0u) throw std::runtime_error("Missing block in " + name);
            ids.push_back(r);
        }
        writev(name+".ids", ids);
        for (U pos = 0; pos+1 < t.size(); ++pos) {
            U key = dense(t[pos]);
            U wanted = t[pos+1], rotated = rotate1(t[pos]);
            for (U k = offsets[key]; k < offsets[key+1]; ++k) {
                U p = pairs[k];
                int i = p >> 14, j = p & 16383;
                for (int code = 0; code < 4; ++code) {
                    int di = code & 1 ? -1 : 1, dj = code & 2 ? -1 : 1;
                    if (U(i+di) >= a.size() || U(j+dj) >= b.size()) continue;
                    U s = (a[i+di] + b[j+dj]) & MASK;
                    for (U feedback = 0; feedback < 2; ++feedback) {
                        if ((feedback ? ((s+rotated) & MASK) : s) != wanted) continue;
                        U n = 2;
                        while (pos+n < t.size()) {
                            int x = i+di*int(n), y = j+dj*int(n);
                            if (U(x) >= a.size() || U(y) >= b.size()) break;
                            U out = (a[x]+b[y]) & MASK;
                            if (feedback) out = (out + rotate1(t[pos+n-1])) & MASK;
                            if (out != t[pos+n]) break;
                            ++n;
                        }
                        spans.insert(spans.end(), {pos, n, p, U(code+4*feedback)});
                    }
                }
            }
        }
        writev(name+".runs", spans);
    }
} catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
}
