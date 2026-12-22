#include "testlib.h"
#include <bits/stdc++.h>
using namespace std;

// 시나리오(inf) 형식
//   1행: N (2 <= N <= 1,000,000)
//   2행: 길이 N 문자열, 각 문자는 T(참말) / F(거짓말) / R(변덕)
//   3행: 변덕 로봇의 동전에 쓰는 64비트 시드
//
// 학생 질문
//   ? 1 i j x  : "당신은 x 로봇입니까?"  (x = T 또는 F)
//   ? 2 i j    : "당신은 지금, 직전에 대답할 때와 같은 모드로 대답하고 있습니까?"
//                (구간의 모든 로봇이 이전에 한 번 이상 대답했어야 함. 직전이 질문 2여도 됨)
//   ! t f      : 정답 제출
// 응답: True라고 대답한 로봇 수. 잘못된 질문이면 -1을 보내고 오답 처리.

int n;
string type_;            // 'T','F','R'  (0-indexed)
vector<signed char> lastMode;  // 0 = 대답한 적 없음, 1 = 참말, 2 = 거짓말
mt19937_64 coin;

static void reject(const char *msg) {
    cout << -1 << endl;
    quitf(_wa, "%s", msg);
}

int main(int argc, char *argv[]) {
    registerInteraction(argc, argv);

    n = inf.readInt();
    type_ = inf.readToken();
    unsigned long long seed = inf.readUnsignedLong();
    coin.seed(seed);
    lastMode.assign(n, 0);

    int limit = 86;

    cout << n << endl;

    int queries = 0;
    while (true) {
        string op = ouf.readToken();
        if (op == "!") {
            long long t = ouf.readLong(), f = ouf.readLong();
            if (t < 1 || t > n || f < 1 || f > n)
                quitf(_wa, "answer out of range: %lld %lld", t, f);
            if (type_[t - 1] != 'T')
                quitf(_wa, "robot %lld is not a truth-teller (%c)", t, type_[t - 1]);
            if (type_[f - 1] != 'F')
                quitf(_wa, "robot %lld is not a liar (%c)", f, type_[f - 1]);
            quitf(_ok, "correct, %d queries (limit %d)", queries, limit);
        }
        if (op != "?") reject("unknown command");

        long long kind = ouf.readLong();
        long long i = ouf.readLong(), j = ouf.readLong();
        if (kind != 1 && kind != 2) reject("question type must be 1 or 2");
        if (i < 1 || j > n || i > j) reject("invalid interval");
        char x = 0;
        if (kind == 1) {
            string xs = ouf.readToken();
            if (xs != "T" && xs != "F") reject("x must be T or F");
            x = xs[0];
        }
        if (++queries > limit) reject("too many queries");

        if (kind == 2)
            for (long long k = i - 1; k < j; k++)
                if (lastMode[k] == 0) reject("question 2 to a robot that has never answered");

        long long cnt = 0;
        unsigned long long bits = 0;
        int left = 0;
        for (long long k = i - 1; k < j; k++) {
            // 1) 이번 대답의 모드 결정 (1 = 참말, 2 = 거짓말)
            int mode;
            if (type_[k] == 'T') mode = 1;
            else if (type_[k] == 'F') mode = 2;
            else {
                if (left == 0) { bits = coin(); left = 64; }
                mode = (bits & 1) ? 1 : 2;
                bits >>= 1; left--;
            }
            // 2) 질문의 실제 진릿값
            bool s;
            if (kind == 1) s = (type_[k] == x);
            else s = (lastMode[k] == mode);
            // 3) 모드대로 대답
            bool say = (mode == 1) ? s : !s;
            if (say) cnt++;
            lastMode[k] = (signed char)mode;
        }
        cout << cnt << endl;
    }
}