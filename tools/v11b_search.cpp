// Sender only. Native uint32 words over pipes to the Python process on this host.
// Input: A count, B count, number of targets, A and B keys, then sized targets.
// Keys are four 6-bit values separated by a spare bit as in drt_v10d.keys.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <string>

using U = std::uint32_t;
using Words = std::vector<U>;
constexpr U MASK = 63u * (1 + 128 + 128*128 + 128*128*128);
constexpr U NONE = ~0u;

static U read_word() {
    U v;
    if (!std::cin.read(reinterpret_cast<char*>(&v), sizeof v))
        throw std::runtime_error("Truncated search input");
    return v;
}
static Words read_keys(U n) {
    Words v(n);
    for (U &x : v) {
        x = read_word();
        if (x & ~MASK) throw std::runtime_error("Invalid symbol key");
    }
    return v;
}
static void emit(U v) { std::cout.write(reinterpret_cast<const char*>(&v), sizeof v); }
static void send(const Words &v) {
    for (U x : v) emit(x);
}

// Remove the spacer bits only for dense table indexing.
static U dense(U k) {
    return (k & 63) | ((k >> 1) & (63u << 6)) |
           ((k >> 2) & (63u << 12)) | ((k >> 3) & (63u << 18));
}

struct Search {
    Words a, b;
    Words slots = Words(1u << 24, NONE);
    std::vector<Words> matches;

    void add(const Words &target) {
        for (U key : target) {
            U &slot = slots[dense(key)];
            if (slot == NONE) {
                slot = static_cast<U>(matches.size());
                matches.emplace_back();
            }
        }
    }
    void index() {
        if (matches.empty()) return;
        // Keep every pair in lexicographic order, only for requested keys.
        std::vector<std::uint8_t> wanted(1u << 24);
        for (U i = 0; i < slots.size(); ++i) wanted[i] = slots[i] != NONE;
        for (U i = 0; i < a.size(); ++i) {
            for (U j = 0; j < b.size(); ++j) {
                U k = dense(a[i] + b[j]);
                if (wanted[k]) matches[slots[k]].push_back((i << 14) | j);
            }
        }
    }
    const Words &choices(U key) const { return matches[slots[dense(key)]]; }

    // Greedy longest run from the next uncovered position. The first two
    // pairs determine both steps. Every later pair must be in bounds and exact.
    void runs(const Words &t, bool first_only) const {
        Words result;
        for (U pos = 0; pos + 2 < t.size(); ) {
            const auto &p = choices(t[pos]);
            const auto &q = choices(t[pos+1]);
            U best = 2, x0 = 0, x1 = 0;
            for (U x : p) {
                for (U y : q) {
                    int i = y >> 14, j = y & 16383;
                    const int di = i - int(x >> 14), dj = j - int(x & 16383);
                    U len = 2;
                    while (pos + len < t.size()) {
                        i += di;
                        j += dj;
                        if (U(i) >= a.size() || U(j) >= b.size() ||
                            ((a[i] + b[j]) & MASK) != t[pos+len]) break;
                        if (first_only && choices(t[pos+len])[0] != ((U(i) << 14) | U(j))) break;
                        ++len;
                    }
                    if (len > best) { best = len; x0 = x; x1 = y; }
                    if (first_only || pos + best == t.size()) break;
                }
                if (first_only || pos + best == t.size()) break;
            }
            if (best > 2) {
                result.insert(result.end(), {pos, best, x0, x1});
                pos += best;
            } else ++pos;
        }
        emit(static_cast<U>(result.size()/4));
        send(result);
    }
    // V12. Project every valid pair onto one address. Once that address is
    // chosen the other is unique because each dictionary is deduplicated.
    template<bool predict_b>
    void single(const Words &t) const {
        auto rank = [](U x) { return predict_b ? x & 16383 : x >> 14; };
        auto other = [](U x) { return predict_b ? x >> 14 : x & 16383; };
        auto find = [&](U key, int addr) {
            for (U x : choices(key)) if (rank(x) == U(addr)) return x;
            return NONE;
        };
        Words seen(predict_b ? b.size() : a.size(), NONE), result;
        for (U pos = 0; pos + 2 < t.size();) {
            // Stamp the third-position ranks for O(1) membership tests.
            for (U z : choices(t[pos+2])) seen[rank(z)] = pos;
            U best = 2, x0 = 0, x1 = 0;
            for (U x : choices(t[pos])) {
                for (U y : choices(t[pos+1])) {
                    const int step = int(rank(y)) - int(rank(x));
                    int addr = int(rank(y)) + step;
                    if (U(addr) >= seen.size() || seen[addr] != pos) continue;
                    U len = 3;
                    while (pos+len < t.size()) {
                        addr += step;
                        if (U(addr) >= seen.size() || find(t[pos+len], addr) == NONE) break;
                        ++len;
                    }
                    if (len > best) { best = len; x0 = rank(x); x1 = rank(y); }
                    if (pos+best == t.size()) break;
                }
                if (pos+best == t.size()) break;
            }
            if (best == 2) { ++pos; continue; }
            result.insert(result.end(), {pos, best, x0, x1});
            int addr = int(x0);
            for (U k = 0; k < best; ++k) {
                const U pair = find(t[pos+k], addr);
                if (pair == NONE) throw std::runtime_error("Lost pair");
                result.push_back(other(pair));
                addr += int(x1)-int(x0);
            }
            pos += best;
        }
        emit(static_cast<U>(result.size()));
        send(result);
    }
    void solve(const Words &t, bool one_side) const {
        bool complete = true;
        for (U key : t) {
            const auto &v = choices(key);
            emit(static_cast<U>(v.size()));
            emit(v.empty() ? NONE : v.front());
            if (v.empty()) complete = false;
        }
        if (complete && one_side) {
            single<false>(t);
            single<true>(t);
        } else if (complete) {
            runs(t, true);
            runs(t, false);
        }
    }
};

int main(int argc, char **argv) try {
    const bool one_side = argc == 2 && std::string(argv[1]) == "--single";
    if (argc != 1 && !one_side) throw std::runtime_error("Invalid search mode");
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    U na = read_word(), nb = read_word(), n = read_word();
    if (!na || !nb || na > 32768 || nb > 16384 || !n || n > 1024)
        throw std::runtime_error("Invalid table sizes");
    Search s;
    s.a = read_keys(na);
    s.b = read_keys(nb);
    std::vector<Words> targets;
    U available = 4000000;
    for (U k = 0; k < n; ++k) {
        U size = read_word();
        if (size > available) throw std::runtime_error("Batch too large");
        available -= size;
        targets.push_back(read_keys(size));
        s.add(targets.back());
    }
    s.index();
    for (const auto &t : targets) s.solve(t, one_side);
    return std::cout ? 0 : 1;
} catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
}
