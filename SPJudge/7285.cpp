// Dobble special judge (testlib)
//   입력 : n m
//   출력 : 첫째 줄에 k (불가능하면 -1), 그 뒤 n줄에 각 카드의 그림 k개
//   제약 : 1 <= n <= 1000, 1 <= m <= 10^6, n >= 7 이면 m >= n(n+1)/2
#include "testlib.h"
#include <bits/stdc++.h>
using namespace std;

static int N;                       // n <= 6 열거용
static bool cov[6][6];
static vector<vector<int>> curLines;
static set<pair<int,int>> spaces;   // (S, D)

// n <= 6 : n점 위의 모든 선형공간을 열거해 (S, D)를 모은다.
//   S = sum(|line| - 1),  D = 한 점을 지나는 직선 수의 최댓값
static void enumerate() {
    int a = -1, b = -1;
    for (int i = 0; i < N && a < 0; i++)
        for (int j = i + 1; j < N; j++)
            if (!cov[i][j]) { a = i; b = j; break; }
    if (a < 0) {
        int S = 0, deg[6] = {0};
        for (auto &l : curLines) {
            S += (int)l.size() - 1;
            for (int x : l) deg[x]++;
        }
        int D = 0;
        for (int i = 0; i < N; i++) D = max(D, deg[i]);
        spaces.insert({S, D});
        return;
    }
    vector<int> cand;
    for (int c = 0; c < N; c++)
        if (c != a && c != b && !cov[min(a, c)][max(a, c)] && !cov[min(b, c)][max(b, c)])
            cand.push_back(c);
    int C = (int)cand.size();
    for (int mask = 0; mask < (1 << C); mask++) {
        vector<int> l = {a, b};
        for (int i = 0; i < C; i++) if (mask >> i & 1) l.push_back(cand[i]);
        bool ok = true;
        for (size_t i = 2; i < l.size() && ok; i++)
            for (size_t j = i + 1; j < l.size(); j++)
                if (cov[min(l[i], l[j])][max(l[i], l[j])]) { ok = false; break; }
        if (!ok) continue;
        vector<pair<int,int>> ps;
        for (size_t i = 0; i < l.size(); i++)
            for (size_t j = i + 1; j < l.size(); j++)
                ps.push_back({min(l[i], l[j]), max(l[i], l[j])});
        for (auto &p : ps) cov[p.first][p.second] = true;
        curLines.push_back(l);
        enumerate();
        curLines.pop_back();
        for (auto &p : ps) cov[p.first][p.second] = false;
    }
}

// 유효한 구성이 존재하는가?
static bool existsConfig(long long n, long long m) {
    if (n <= 6) {
        N = (int)n;
        spaces.clear(); curLines.clear();
        memset(cov, 0, sizeof(cov));
        enumerate();
        for (auto &sd : spaces)
            if ((m + sd.first) % n == 0 && (m + sd.first) / n >= sd.second) return true;
        return false;
    }
    if (2 * m >= n * (n + 1)) return true;   // 삼각형 + 간선 구성으로 항상 가능
    if (m == 1) return true;                 // 모든 카드가 {1}
    if (m < n) return false;                 // 드브라윈-에르되시 정리
    quitf(_fail, "judge error: 제약 조건을 벗어난 입력 (n=%lld, m=%lld)", n, m);
}

// 다음 비어 있지 않은 줄의 토큰들을 읽는다. 더 읽을 줄이 없으면 false.
static bool nextTokens(vector<long long> &out, int lineNo) {
    out.clear();
    while (!ouf.seekEof()) {
        string s = ouf.readLine();
        const char *p = s.c_str();
        bool any = false;
        while (*p) {
            while (*p == ' ' || *p == '\t' || *p == '\r') p++;
            if (!*p) break;
            char *end;
            errno = 0;
            long long v = strtoll(p, &end, 10);
            if (end == p || errno == ERANGE)
                quitf(_wa, "%d번째 줄에 정수가 아닌 값이 있음", lineNo);
            out.push_back(v);
            any = true;
            p = end;
        }
        if (any) return true;
    }
    return false;
}

int main(int argc, char *argv[]) {
    registerTestlibCmd(argc, argv);

    long long n = inf.readLong(1LL, 1000LL, "n");
    long long m = inf.readLong(1LL, 1000000LL, "m");

    vector<long long> tok;
    if (!nextTokens(tok, 1)) quitf(_wa, "출력이 비어 있음");
    if (tok.size() != 1u) quitf(_wa, "첫째 줄에는 k 하나만 출력해야 함 (토큰 %d개)", (int)tok.size());
    long long k = tok[0];

    bool possible = existsConfig(n, m);

    // ---- -1 처리 ----
    if (k == -1) {
        if (nextTokens(tok, 2)) quitf(_wa, "-1 뒤에 추가 출력이 있음");
        if (possible) quitf(_wa, "구성이 존재하는데 -1을 출력함");
        quitf(_ok, "-1");
    }
    if (!possible) quitf(_wa, "구성이 불가능한 입력인데 구성을 출력함");
    if (k < 1 || k > m) quitf(_wa, "k = %lld 는 유효하지 않음 (1 <= k <= m = %lld)", k, m);

    // ---- 카드 읽기 ----
    vector<int> cnt0((size_t)m + 1, 0);               // 그림별 등장 횟수
    vector<int> start((size_t)m + 2, 0);              // CSR 오프셋
    vector<int> flat((size_t)n * (size_t)k);          // 카드별 그림 (1차원)
    for (int i = 0; i < n; i++) {
        if (!nextTokens(tok, i + 2))
            quitf(_wa, "카드 줄 수가 부족함 (%d줄만 출력됨, %lld줄 필요)", i, n);
        if ((long long)tok.size() != k)
            quitf(_wa, "%d번째 카드의 그림 수가 %d개 (k = %lld)", i + 1, (int)tok.size(), k);
        for (int t = 0; t < k; t++) {
            long long p = tok[t];
            if (p < 1 || p > m)
                quitf(_wa, "%d번째 카드의 그림 번호 %lld 가 범위 [1, %lld] 를 벗어남", i + 1, p, m);
            flat[(size_t)i * k + t] = (int)p;
            cnt0[(size_t)p]++;
        }
        // 카드 내 중복 검사
        vector<long long> s(tok);
        sort(s.begin(), s.end());
        for (int t = 1; t < k; t++)
            if (s[t] == s[t - 1])
                quitf(_wa, "%d번째 카드에 그림 %lld 가 중복됨", i + 1, s[t]);
    }
    if (nextTokens(tok, (int)n + 2)) quitf(_wa, "카드 %lld줄 뒤에 추가 출력이 있음", n);

    // ---- 모든 그림이 적어도 한 번 등장 ----
    for (long long p = 1; p <= m; p++)
        if (cnt0[(size_t)p] == 0)
            quitf(_wa, "그림 %lld 가 어떤 카드에도 등장하지 않음", p);

    // ---- holders CSR 구성 : holders[p] = 그림 p를 가진 카드 번호(오름차순) ----
    for (long long p = 1; p <= m; p++) start[(size_t)p + 1] = start[(size_t)p] + cnt0[(size_t)p];
    vector<int> pos(start.begin(), start.end());
    vector<int> holder((size_t)n * (size_t)k);
    for (int i = 0; i < n; i++)
        for (int t = 0; t < k; t++) {
            int p = flat[(size_t)i * k + t];
            holder[pos[(size_t)p]++] = i;
        }

    // ---- 어떤 두 카드도 정확히 1개의 그림을 공유 ----
    long long total = n * (n - 1) / 2;
    vector<char> mark((size_t)n * (size_t)n, 0);
    long long pairs = 0;
    for (long long p = 1; p <= m; p++) {
        int lo = start[(size_t)p], hi = start[(size_t)p + 1];
        long long c = hi - lo;
        if (c < 2) continue;
        pairs += c * (c - 1) / 2;
        if (pairs > total) {                              // 반드시 중복 쌍이 존재
            for (int x = lo; x < hi; x++)
                for (int y = x + 1; y < hi; y++) {
                    int a = holder[x], b = holder[y];
                    if (mark[(size_t)a * n + b])
                        quitf(_wa, "%d, %d번째 카드가 그림을 2개 이상 공유함", a + 1, b + 1);
                    mark[(size_t)a * n + b] = 1;
                }
            quitf(_wa, "어떤 두 카드가 그림을 2개 이상 공유함");
        }
        for (int x = lo; x < hi; x++)
            for (int y = x + 1; y < hi; y++) {
                int a = holder[x], b = holder[y];
                if (mark[(size_t)a * n + b])
                    quitf(_wa, "%d, %d번째 카드가 그림을 2개 이상 공유함 (그림 %lld 포함)", a + 1, b + 1, p);
                mark[(size_t)a * n + b] = 1;
            }
    }
    if (pairs != total)
        for (int a = 0; a < n; a++)
            for (int b = a + 1; b < n; b++)
                if (!mark[(size_t)a * n + b])
                    quitf(_wa, "%d, %d번째 카드가 공유하는 그림이 없음", a + 1, b + 1);

    quitf(_ok, "n = %lld, m = %lld, k = %lld", n, m, k);
}