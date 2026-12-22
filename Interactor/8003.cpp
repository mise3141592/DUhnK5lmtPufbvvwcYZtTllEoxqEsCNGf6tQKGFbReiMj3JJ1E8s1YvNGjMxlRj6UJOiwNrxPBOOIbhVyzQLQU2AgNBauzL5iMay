#include "testlib.h"
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

const ll M = 1000000000LL;
const int N_MAX = 100000;
const int QUERY_LIMIT = 33;

// ============================ SHA-256 ============================
struct SHA256 {
    static uint32_t rotr(uint32_t x, int n) { return (x >> n) | (x << (32 - n)); }
    static vector<uint8_t> hash(const string& msg) {
        static const uint32_t K[64] = {
            0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
            0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
            0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
            0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
            0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
            0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
            0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
            0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
        uint32_t h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,
                         0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
        vector<uint8_t> d(msg.begin(), msg.end());
        uint64_t bits = (uint64_t)d.size() * 8;
        d.push_back(0x80);
        while (d.size() % 64 != 56) d.push_back(0);
        for (int i = 7; i >= 0; i--) d.push_back((uint8_t)(bits >> (8 * i)));
        for (size_t off = 0; off < d.size(); off += 64) {
            uint32_t w[64];
            for (int i = 0; i < 16; i++)
                w[i] = (uint32_t)d[off + 4*i] << 24 | (uint32_t)d[off + 4*i + 1] << 16 |
                       (uint32_t)d[off + 4*i + 2] << 8 | d[off + 4*i + 3];
            for (int i = 16; i < 64; i++) {
                uint32_t s0 = rotr(w[i-15], 7) ^ rotr(w[i-15], 18) ^ (w[i-15] >> 3);
                uint32_t s1 = rotr(w[i-2], 17) ^ rotr(w[i-2], 19) ^ (w[i-2] >> 10);
                w[i] = w[i-16] + s0 + w[i-7] + s1;
            }
            uint32_t a=h[0],b=h[1],c=h[2],e=h[4],f=h[5],g=h[6],hh=h[7],dd=h[3];
            for (int i = 0; i < 64; i++) {
                uint32_t S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
                uint32_t ch = (e & f) ^ (~e & g);
                uint32_t t1 = hh + S1 + ch + K[i] + w[i];
                uint32_t S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
                uint32_t mj = (a & b) ^ (a & c) ^ (b & c);
                uint32_t t2 = S0 + mj;
                hh = g; g = f; f = e; e = dd + t1; dd = c; c = b; b = a; a = t1 + t2;
            }
            h[0]+=a; h[1]+=b; h[2]+=c; h[3]+=dd; h[4]+=e; h[5]+=f; h[6]+=g; h[7]+=hh;
        }
        vector<uint8_t> out(32);
        for (int i = 0; i < 8; i++)
            for (int j = 0; j < 4; j++) out[4*i + j] = (uint8_t)(h[i] >> (24 - 8*j));
        return out;
    }
};

// ============== Python random.Random 과 동일한 MT19937 ==============
struct PyRandom {
    uint32_t mt[624]; int mti;
    void init_genrand(uint32_t s) {
        mt[0] = s;
        for (mti = 1; mti < 624; mti++)
            mt[mti] = 1812433253U * (mt[mti-1] ^ (mt[mti-1] >> 30)) + (uint32_t)mti;
    }
    void init_by_array(const vector<uint32_t>& key) {
        init_genrand(19650218U);
        size_t i = 1, j = 0, k = max<size_t>(624, key.size());
        for (; k; k--) {
            mt[i] = (mt[i] ^ ((mt[i-1] ^ (mt[i-1] >> 30)) * 1664525U)) + key[j] + (uint32_t)j;
            i++; j++;
            if (i >= 624) { mt[0] = mt[623]; i = 1; }
            if (j >= key.size()) j = 0;
        }
        for (k = 623; k; k--) {
            mt[i] = (mt[i] ^ ((mt[i-1] ^ (mt[i-1] >> 30)) * 1566083941U)) - (uint32_t)i;
            i++;
            if (i >= 624) { mt[0] = mt[623]; i = 1; }
        }
        mt[0] = 0x80000000U;
    }
    explicit PyRandom(uint64_t seed) {           // random.Random(int)
        vector<uint32_t> key;
        while (seed) { key.push_back((uint32_t)seed); seed >>= 32; }
        if (key.empty()) key.push_back(0);
        init_by_array(key);
    }
    uint32_t genrand_uint32() {
        static const uint32_t mag01[2] = {0U, 0x9908b0dfU};
        uint32_t y;
        if (mti >= 624) {
            int kk;
            for (kk = 0; kk < 624 - 397; kk++) {
                y = (mt[kk] & 0x80000000U) | (mt[kk+1] & 0x7fffffffU);
                mt[kk] = mt[kk+397] ^ (y >> 1) ^ mag01[y & 1U];
            }
            for (; kk < 623; kk++) {
                y = (mt[kk] & 0x80000000U) | (mt[kk+1] & 0x7fffffffU);
                mt[kk] = mt[kk+(397-624)] ^ (y >> 1) ^ mag01[y & 1U];
            }
            y = (mt[623] & 0x80000000U) | (mt[0] & 0x7fffffffU);
            mt[623] = mt[396] ^ (y >> 1) ^ mag01[y & 1U];
            mti = 0;
        }
        y = mt[mti++];
        y ^= (y >> 11);
        y ^= (y << 7) & 0x9d2c5680U;
        y ^= (y << 15) & 0xefc60000U;
        y ^= (y >> 18);
        return y;
    }
    // random.choice 에 쓰이는 _randbelow (n < 2^31 이면 충분)
    int randbelow(int n) {
        int k = 32 - __builtin_clz((unsigned)n);   // n.bit_length()
        uint32_t r;
        do r = genrand_uint32() >> (32 - k); while (r >= (uint32_t)n);
        return (int)r;
    }
};

// ============================ 응답 로직 ============================
// interactor.py 의 answer() 와 난수 소비 순서까지 동일
const char* NAMES[4] = {"UP", "DOWN", "LEFT", "RIGHT"};
const int UX[4] = {0, 0, -1, 1};
const int UY[4] = {1, -1, 0, 0};

vector<pair<ll,ll>> pts;

string answer(PyRandom& rng, ll a, ll b) {
    ll best = LLONG_MAX;
    for (auto& p : pts) best = min(best, llabs(p.first - a) + llabs(p.second - b));
    if (best == 0) return "FOUND";
    vector<int> cands;
    for (int i = 0; i < (int)pts.size(); i++)
        if (llabs(pts[i].first - a) + llabs(pts[i].second - b) == best) cands.push_back(i);
    int s = cands.size() == 1 ? cands[0] : cands[rng.randbelow((int)cands.size())];
    ll dx = pts[s].first - a, dy = pts[s].second - b;
    ll val[4], mx = LLONG_MIN;
    for (int d = 0; d < 4; d++) { val[d] = dx * UX[d] + dy * UY[d]; mx = max(mx, val[d]); }
    vector<int> opts;
    for (int d = 0; d < 4; d++) if (val[d] == mx) opts.push_back(d);
    int d = opts.size() == 1 ? opts[0] : opts[rng.randbelow((int)opts.size())];
    return NAMES[d];
}

// "-?(0|[1-9][0-9]*)" 이고 12자 이하인지 (+3, 03, 3.0, 1e9 등 거부)
bool parseInt(const string& s, ll& v) {
    if (s.empty() || s.size() > 12) return false;
    size_t i = (s[0] == '-') ? 1 : 0;
    if (i == s.size()) return false;
    if (s[i] == '0' && i + 1 != s.size()) return false;
    for (size_t j = i; j < s.size(); j++) if (!isdigit((unsigned char)s[j])) return false;
    v = stoll(s);
    return true;
}

string shorten(const string& s) { return s.size() > 50 ? s.substr(0, 50) + "..." : s; }

int main(int argc, char* argv[]) {
    // 루오구가 넘기는 <출력 파일>·<정답 파일> 경로(없거나 쓰기 불가일 수 있음)에
    // 의존하지 않도록, testlib에는 입력 파일(argv[1])만 실제 경로로 넘긴다.
    // 둘째·셋째 인자는 항상 존재하고 쓸 수 있는 /dev/null로 고정한다.
    char* fixed[] = {argv[0], argc > 1 ? argv[1] : (char*)"", (char*)"/dev/null", (char*)"/dev/null", NULL};
    registerInteraction(4, fixed);

    // ---- 시나리오 읽기 (형식이 틀리면 testlib가 _fail 처리) ----
    int n = inf.readInt(1, N_MAX, "n");
    string seedText = to_string(n);
    set<pair<ll,ll>> seen;
    for (int i = 0; i < n; i++) {
        ll x = inf.readLong(-M, M, "x"), y = inf.readLong(-M, M, "y");
        if (!seen.insert({x, y}).second)
            quitf(_fail, "duplicate portal (%lld, %lld)", x, y);
        pts.push_back({x, y});
        seedText += " " + to_string(x) + " " + to_string(y);
    }
    vector<uint8_t> h = SHA256::hash(seedText);
    uint64_t seed = 0;
    for (int i = 0; i < 8; i++) seed = (seed << 8) | h[i];
    PyRandom rng(seed);

    // ---- 인터랙션 ----
    int q = 0;
    while (true) {
        if (ouf.seekEof())                       // 빈 줄은 건너뛰고, 끝이면 오답
            quitf(_wa, "program ended without FOUND after %d queries", q);
        string line = ouf.readLine();
        while (!line.empty() && (line.back() == '\r' || line.back() == ' ')) line.pop_back();

        vector<string> tok;
        { istringstream ss(line); string t; while (ss >> t) tok.push_back(t); }
        if (tok.size() != 3 || tok[0] != "?")
            quitf(_wa, "invalid output format: '%s'", shorten(line).c_str());
        ll a, b;
        if (!parseInt(tok[1], a) || !parseInt(tok[2], b))
            quitf(_wa, "invalid integer: '%s'", shorten(line).c_str());
        if (a < -M || a > M || b < -M || b > M)
            quitf(_wa, "query out of map: (%lld, %lld)", a, b);
        if (++q > QUERY_LIMIT)
            quitf(_wa, "query limit exceeded (%d)", QUERY_LIMIT);

        string res = answer(rng, a, b);
        cout << res << endl;                     // endl 이 flush
        if (res == "FOUND") {
            tout << q << endl;
            quitf(_ok, "found in %d queries", q);
        }
    }
}