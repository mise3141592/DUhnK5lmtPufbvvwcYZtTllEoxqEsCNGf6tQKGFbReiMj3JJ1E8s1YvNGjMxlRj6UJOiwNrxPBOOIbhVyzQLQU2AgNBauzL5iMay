#include "testlib.h"
// Core rules engine: black full army vs white "L" (Amazon = Q + N), no white king.
#include <bits/stdc++.h>
using namespace std;

// square = rank*8 + file, rank 0 = "1", file 0 = 'a'
static inline int SQ(int f, int r) { return r * 8 + f; }
static inline int FI(int s) { return s & 7; }
static inline int RK(int s) { return s >> 3; }
static inline bool INB(int f, int r) { return f >= 0 && f < 8 && r >= 0 && r < 8; }
static inline string SQN(int s) { string t; t += char('a' + FI(s)); t += char('1' + RK(s)); return t; }

static const int KN[8][2] = {{1,2},{2,1},{2,-1},{1,-2},{-1,-2},{-2,-1},{-2,1},{-1,2}};
static const int DIRS[8][2] = {{1,0},{-1,0},{0,1},{0,-1},{1,1},{1,-1},{-1,1},{-1,-1}};

struct Board {
    char b[64];   // '.', or black piece: k q r b n p
    int L;        // Amazon square
    bool cK = true, cA = true, cH = true; // black castling: king unmoved, a8 rook unmoved, h8 rook unmoved
};

static Board initialBoard() {
    Board B;
    for (int i = 0; i < 64; i++) B.b[i] = '.';
    const char* back = "rnbqkbnr";
    for (int f = 0; f < 8; f++) { B.b[SQ(f, 7)] = back[f]; B.b[SQ(f, 6)] = 'p'; }
    B.L = SQ(4, 0);
    return B;
}

// Is square s attacked by black pieces? blocker = extra occupied square (amazon) or -1.
static bool blackAttacks(const char* b, int s, int blocker) {
    int f = FI(s), r = RK(s);
    // pawns: black pawn at (f+-1, r+1) attacks (f, r)
    for (int df = -1; df <= 1; df += 2) {
        int ff = f + df, rr = r + 1;
        if (INB(ff, rr) && b[SQ(ff, rr)] == 'p') return true;
    }
    for (auto& k : KN) {
        int ff = f + k[0], rr = r + k[1];
        if (INB(ff, rr) && b[SQ(ff, rr)] == 'n') return true;
    }
    for (auto& d : DIRS) {
        int ff = f + d[0], rr = r + d[1];
        if (INB(ff, rr) && b[SQ(ff, rr)] == 'k') return true;
    }
    for (int di = 0; di < 8; di++) {
        bool orth = di < 4;
        int ff = f + DIRS[di][0], rr = r + DIRS[di][1];
        while (INB(ff, rr)) {
            int t = SQ(ff, rr);
            if (t == blocker) break;
            char c = b[t];
            if (c != '.') {
                if (c == 'q' || (orth && c == 'r') || (!orth && c == 'b')) return true;
                break;
            }
            ff += DIRS[di][0]; rr += DIRS[di][1];
        }
    }
    return false;
}

// Does Amazon at a attack square s (black pieces block)?
static bool amazonAttacks(const char* b, int a, int s) {
    int df = FI(s) - FI(a), dr = RK(s) - RK(a);
    if (df == 0 && dr == 0) return false;
    int adf = abs(df), adr = abs(dr);
    if ((adf == 1 && adr == 2) || (adf == 2 && adr == 1)) return true;
    if (!(df == 0 || dr == 0 || adf == adr)) return false;
    int sf = (df > 0) - (df < 0), sr = (dr > 0) - (dr < 0);
    int ff = FI(a) + sf, rr = RK(a) + sr;
    while (SQ(ff, rr) != s) {
        if (b[SQ(ff, rr)] != '.') return false;
        ff += sf; rr += sr;
    }
    return true;
}

static int findKing(const char* b) { for (int i = 0; i < 64; i++) if (b[i] == 'k') return i; return -1; }

static bool amazonInCheck(const Board& B) { return blackAttacks(B.b, B.L, -1); }
static bool blackInCheck(const Board& B) { return amazonAttacks(B.b, B.L, findKing(B.b)); }

// Legal Amazon destinations from B.L
static vector<int> amazonMoves(const Board& B) {
    vector<int> res;
    char tmp[64];
    auto tryDest = [&](int d) {
        char c = B.b[d];
        if (c == 'k') return; // never legal (would mean black was left in check)
        memcpy(tmp, B.b, 64);
        tmp[d] = '.';
        if (!blackAttacks(tmp, d, -1)) res.push_back(d);
    };
    int f = FI(B.L), r = RK(B.L);
    for (auto& k : KN) { int ff = f + k[0], rr = r + k[1]; if (INB(ff, rr)) tryDest(SQ(ff, rr)); }
    for (auto& d : DIRS) {
        int ff = f + d[0], rr = r + d[1];
        while (INB(ff, rr)) {
            int t = SQ(ff, rr);
            tryDest(t);
            if (B.b[t] != '.') break;
            ff += d[0]; rr += d[1];
        }
    }
    return res;
}

struct BMove { int from, to; char promo; int castle; }; // castle: 0 none, 1 = O-O, 2 = O-O-O

static void applyBlack(Board& B, const BMove& m) {
    if (m.castle == 1) {
        B.b[SQ(4,7)] = '.'; B.b[SQ(7,7)] = '.'; B.b[SQ(6,7)] = 'k'; B.b[SQ(5,7)] = 'r';
        B.cK = false; return;
    }
    if (m.castle == 2) {
        B.b[SQ(4,7)] = '.'; B.b[SQ(0,7)] = '.'; B.b[SQ(2,7)] = 'k'; B.b[SQ(3,7)] = 'r';
        B.cK = false; return;
    }
    char c = B.b[m.from];
    B.b[m.from] = '.';
    B.b[m.to] = m.promo ? m.promo : c;
    if (c == 'k') B.cK = false;
    if (m.from == SQ(0,7) || m.to == SQ(0,7)) B.cA = false;
    if (m.from == SQ(7,7) || m.to == SQ(7,7)) B.cH = false;
}

// All legal black moves (Amazon cannot be captured: it's white's royal piece).
static vector<BMove> blackMoves(const Board& B) {
    vector<BMove> ps;
    auto occ = [&](int s) { return B.b[s] != '.' || s == B.L; };
    for (int s = 0; s < 64; s++) {
        char c = B.b[s];
        if (c == '.') continue;
        int f = FI(s), r = RK(s);
        if (c == 'p') {
            int r1 = r - 1;
            if (r1 >= 0 && !occ(SQ(f, r1))) {
                // Rule: black may not promote; moving a pawn to rank 1 is forbidden (WA).
                if (r1 > 0) ps.push_back({s, SQ(f, r1), 0, 0});
                if (r == 6 && !occ(SQ(f, r - 2))) ps.push_back({s, SQ(f, r - 2), 0, 0});
            }
            continue; // pawn captures: only possible target would be the Amazon -> never
        }
        if (c == 'n' || c == 'k') {
            for (int i = 0; i < 8; i++) {
                int ff = f + (c == 'n' ? KN[i][0] : DIRS[i][0]);
                int rr = r + (c == 'n' ? KN[i][1] : DIRS[i][1]);
                if (INB(ff, rr) && !occ(SQ(ff, rr))) ps.push_back({s, SQ(ff, rr), 0, 0});
            }
            continue;
        }
        int lo = (c == 'b') ? 4 : 0, hi = (c == 'r') ? 4 : 8;
        for (int di = lo; di < hi; di++) {
            int ff = f + DIRS[di][0], rr = r + DIRS[di][1];
            while (INB(ff, rr) && !occ(SQ(ff, rr))) {
                ps.push_back({s, SQ(ff, rr), 0, 0});
                ff += DIRS[di][0]; rr += DIRS[di][1];
            }
        }
    }
    // castling
    if (B.cK && B.b[SQ(4,7)] == 'k' && !blackInCheck(B)) {
        auto safe = [&](int s) { return !amazonAttacks(B.b, B.L, s); };
        if (B.cH && B.b[SQ(7,7)] == 'r' && !occ(SQ(5,7)) && !occ(SQ(6,7)) && safe(SQ(5,7)) && safe(SQ(6,7)))
            ps.push_back({SQ(4,7), SQ(6,7), 0, 1});
        if (B.cA && B.b[SQ(0,7)] == 'r' && !occ(SQ(1,7)) && !occ(SQ(2,7)) && !occ(SQ(3,7)) && safe(SQ(3,7)) && safe(SQ(2,7)))
            ps.push_back({SQ(4,7), SQ(2,7), 0, 2});
    }
    vector<BMove> res;
    for (auto& m : ps) {
        Board C = B; applyBlack(C, m);
        if (!blackInCheck(C)) res.push_back(m);
    }
    return res;
}

static char upperPiece(char c) { return (char)toupper(c); }

// SAN for a black move in position B (before the move), including +/#.
static string blackSAN(const Board& B, const BMove& m) {
    string s;
    if (m.castle == 1) s = "O-O";
    else if (m.castle == 2) s = "O-O-O";
    else {
        char c = B.b[m.from];
        bool cap = B.b[m.to] != '.'; // never true here (no white pieces except L)
        if (c == 'p') {
            if (cap) { s += char('a' + FI(m.from)); s += 'x'; }
            s += SQN(m.to);
            if (m.promo) { s += '='; s += upperPiece(m.promo); }
        } else {
            s += upperPiece(c);
            if (c != 'k') {
                bool other = false, sameF = false, sameR = false;
                for (auto& o : blackMoves(B)) {
                    if (o.castle || o.to != m.to || o.from == m.from || B.b[o.from] != c) continue;
                    other = true;
                    if (FI(o.from) == FI(m.from)) sameF = true;
                    if (RK(o.from) == RK(m.from)) sameR = true;
                }
                if (other) {
                    if (!sameF) s += char('a' + FI(m.from));
                    else if (!sameR) s += char('1' + RK(m.from));
                    else s += SQN(m.from);
                }
            }
            if (cap) s += 'x';
            s += SQN(m.to);
        }
    }
    Board C = B; applyBlack(C, m);
    if (amazonInCheck(C)) s += amazonMoves(C).empty() ? "#" : "+";
    return s;
}

// ===================== Interactor =====================
// Secret scenario (inf):   <strategy> <seed> [<k> <move_1> ... <move_k>]
//   strategy: random | greedy | runner | suicide
//     random  - uniform random legal move
//     greedy  - capture the most valuable piece, else give check, else maximise mobility
//     runner  - maximise the number of squares L can still reach (hardest to trap)
//     suicide - minimise its own mobility (tries to provoke stalemate)
//   optional moves ("d2", "d5", ...) are played first, in order, whenever legal.
// Black's move must be SAN that matches exactly one legal move, with x on captures,
// '+' iff L is in check, '#' iff L is checkmated.
// Black may not promote: any pawn move to rank 1 (with or without =X) is WA.

static const int MAX_MOVES = 300;

static string whiteSAN(const Board& before, int d) {
    string s = "L";
    if (before.b[d] != '.') s += 'x';
    s += SQN(d);
    Board C = before; C.b[d] = '.'; C.L = d;
    if (blackInCheck(C)) s += blackMoves(C).empty() ? "#" : "+";
    return s;
}

static int reachCount(const Board& B) {
    // squares L could visit with repeated moves if black stood still
    bitset<64> seen; vector<int> st{B.L}; seen.set(B.L);
    while (!st.empty()) {
        Board C = B; C.L = st.back(); st.pop_back();
        for (int d : amazonMoves(C)) if (C.b[d] == '.' && !seen[d]) { seen.set(d); st.push_back(d); }
    }
    return (int)seen.count();
}

static int pieceValue(char c) {
    switch (c) { case 'q': return 9; case 'r': return 5; case 'b': case 'n': return 3; case 'p': return 1; }
    return 0;
}

// Parse black's SAN token; returns index into legal or -1 (with reason)
static int matchBlack(const Board& B, const vector<BMove>& legal, string tok, string& why) {
    string suffix;
    while (!tok.empty() && (tok.back() == '+' || tok.back() == '#')) { suffix = tok.back() + suffix; tok.pop_back(); }
    if (suffix.size() > 1) { why = "bad suffix"; return -1; }
    int idx = -1;
    if (tok == "O-O" || tok == "O-O-O") {
        int want = tok == "O-O" ? 1 : 2;
        for (int i = 0; i < (int)legal.size(); i++) if (legal[i].castle == want) idx = i;
        if (idx < 0) { why = "illegal castling"; return -1; }
    } else {
        char promo = 0;
        if (tok.find('=') != string::npos) { why = "promotion is not allowed"; return -1; }
        char piece = 'p';
        if (!tok.empty() && string("KQRBN").find(tok[0]) != string::npos) { piece = (char)tolower(tok[0]); tok = tok.substr(1); }
        if (tok.size() < 2) { why = "too short"; return -1; }
        string dst = tok.substr(tok.size() - 2); tok = tok.substr(0, tok.size() - 2);
        if (dst[0] < 'a' || dst[0] > 'h' || dst[1] < '1' || dst[1] > '8') { why = "bad square"; return -1; }
        if (piece == 'p' && dst[1] == '1') { why = "pawn may not advance to rank 1 (no promotion)"; return -1; }
        bool cap = false;
        if (!tok.empty() && tok.back() == 'x') { cap = true; tok.pop_back(); }
        int df = -1, dr = -1;
        for (char c : tok) {
            if (c >= 'a' && c <= 'h' && df < 0 && dr < 0) df = c - 'a';
            else if (c >= '1' && c <= '8' && dr < 0) dr = c - '1';
            else { why = "bad disambiguation"; return -1; }
        }
        int to = SQ(dst[0] - 'a', dst[1] - '1');
        int cnt = 0;
        for (int i = 0; i < (int)legal.size(); i++) {
            const BMove& m = legal[i];
            if (m.castle || m.to != to || B.b[m.from] != piece || m.promo != promo) continue;
            if (df >= 0 && FI(m.from) != df) continue;
            if (dr >= 0 && RK(m.from) != dr) continue;
            idx = i; cnt++;
        }
        if (cnt == 0) { why = "no such legal move"; return -1; }
        if (cnt > 1) { why = "ambiguous"; return -1; }
        bool isCap = B.b[to] != '.';
        if (cap != isCap) { why = "wrong capture mark"; return -1; }
        if (piece == 'p' && isCap && df < 0) { why = "pawn capture needs file"; return -1; }
    }
    Board C = B; applyBlack(C, legal[idx]);
    string need = amazonInCheck(C) ? (amazonMoves(C).empty() ? "#" : "+") : "";
    if (suffix != need) { why = "check/mate mark must be '" + need + "'"; return -1; }
    return idx;
}

int main(int argc, char* argv[]) {
    registerInteraction(argc, argv);
    string strat = inf.readToken();
    long long seed = inf.readLong();
    vector<int> prefer;
    if (!inf.seekEof()) {
        int k = inf.readInt(0, 1000);
        for (int i = 0; i < k; i++) {
            string t = inf.readToken();
            prefer.push_back(SQ(t[0] - 'a', t[1] - '1'));
        }
    }
    mt19937_64 rng(seed);
    size_t pi = 0;
    Board B = initialBoard();

    for (int turn = 1; turn <= MAX_MOVES; turn++) {
        // ---- white ----
        vector<int> mv = amazonMoves(B);
        if (mv.empty()) {
            if (amazonInCheck(B)) quitf(_ok, "checkmate");               // not reachable: handled below
            quitf(_wa, "white (L) is stalemated before move %d", turn);
        }
        int d = -1;
        while (pi < prefer.size() && d < 0) {
            int p = prefer[pi++];
            if (find(mv.begin(), mv.end(), p) != mv.end()) d = p;
        }
        if (d < 0) {
            shuffle(mv.begin(), mv.end(), rng);
            if (strat == "random") d = mv[0];
            else {
                long long best = LLONG_MIN;
                for (int x : mv) {
                    Board C = B; char cap = C.b[x]; C.b[x] = '.'; C.L = x;
                    long long sc;
                    if (strat == "greedy")
                        sc = pieceValue(cap) * 10000LL + (blackInCheck(C) ? 1000 : 0) + (long long)amazonMoves(C).size();
                    else if (strat == "runner")
                        sc = pieceValue(cap) * 10000LL + reachCount(C) * 50LL + (long long)amazonMoves(C).size();
                    else if (strat == "suicide")
                        sc = -(long long)amazonMoves(C).size();
                    else quitf(_fail, "unknown strategy %s", strat.c_str());
                    if (sc > best) { best = sc; d = x; }
                }
            }
        }
        string ws = whiteSAN(B, d);
        B.b[d] = '.'; B.L = d;
        cout << ws << endl;
        vector<BMove> legal = blackMoves(B);
        if (legal.empty()) {
            if (blackInCheck(B)) quitf(_wa, "black was checkmated by %s on move %d", ws.c_str(), turn);
            quitf(_wa, "black is stalemated after %s on move %d", ws.c_str(), turn);
        }

        // ---- black ----
        if (ouf.seekEof()) quitf(_wa, "no move from contestant on move %d", turn);
        string tok = ouf.readToken();
        string why;
        int idx = matchBlack(B, legal, tok, why);
        if (idx < 0) quitf(_wa, "move %d: invalid move '%s' (%s)", turn, tok.c_str(), why.c_str());
        applyBlack(B, legal[idx]);
        if (amazonInCheck(B) && amazonMoves(B).empty())
            quitf(_ok, "checkmate on move %d", turn);
        if (amazonMoves(B).empty())
            quitf(_wa, "move %d: %s stalemates white", turn, tok.c_str());
    }
    quitf(_wa, "game not finished after %d moves each", MAX_MOVES);
}