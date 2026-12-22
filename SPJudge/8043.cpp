// Permutation blocks median sum maximization - special judge (testlib)
#include "testlib.h"
#include <vector>
#include <algorithm>
using namespace std;

static inline long long med3(long long a, long long b, long long c) {
    return a + b + c - max({a, b, c}) - min({a, b, c});
}

int main(int argc, char* argv[]) {
    registerTestlibCmd(argc, argv);

    int t = inf.readInt();
    for (int tc = 1; tc <= t; tc++) {
        int n = inf.readInt();
        int m = 3 * n;

        // 순열 검증: 각 값이 [1, 3n] 범위이고 중복이 없는지
        vector<int> p(m);
        vector<char> seen(m + 1, 0);
        for (int i = 0; i < m; i++) {
            p[i] = ouf.readInt(1, m, format("p[%d]", i + 1).c_str());
            if (seen[p[i]])
                quitf(_wa, "테스트 케이스 #%d: 출력된 배열이 1부터 %d까지의 올바른 순열이 아닙니다. (%d 중복)",
                      tc, m, p[i]);
            seen[p[i]] = 1;
        }

        // 메디안 합 계산
        long long user_sum = 0;
        for (int i = 0; i < n; i++)
            user_sum += med3(p[3 * i], p[3 * i + 1], p[3 * i + 2]);

        // 이론적 최댓값: (3n-1) + (3n-3) + ... + (n+1)
        long long best = 0;
        for (int i = 1; i <= n; i++)
            best += 3LL * n - 2LL * i + 1;

        if (user_sum != best)
            quitf(_wa, "테스트 케이스 #%d: 메디안의 합이 최댓값이 아닙니다. (학생 제출 합: %lld, 최댓값: %lld)",
                  tc, user_sum, best);
    }

    if (!ouf.seekEof())
        quitf(_wa, "출력된 정수의 개수가 기대되는 개수보다 많습니다.");

    quitf(_ok, "정답입니다.");
}