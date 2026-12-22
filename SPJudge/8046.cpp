// Sliding window median sum maximization - special judge (testlib)
#include "testlib.h"
#include <vector>
#include <algorithm>
using namespace std;

static inline long long med3(long long a, long long b, long long c) {
    return a + b + c - max({a, b, c}) - min({a, b, c});
}

static long long windowMedianSum(const vector<int>& a) {
    long long s = 0;
    for (int i = 0; i + 2 < (int)a.size(); i++)
        s += med3(a[i], a[i + 1], a[i + 2]);
    return s;
}

// 산 모양 배열(홀수는 왼쪽부터, 짝수는 오른쪽부터)로 최댓값 계산
static long long maxMedianSum(int n) {
    if (n < 3) return 0;
    vector<int> arr(n);
    int l = 0, r = n - 1;
    for (int i = 1; i <= n; i++) {
        if (i % 2 != 0) arr[l++] = i;
        else arr[r--] = i;
    }
    return windowMedianSum(arr);
}

int main(int argc, char* argv[]) {
    registerTestlibCmd(argc, argv);

    int t = inf.readInt();
    for (int tc = 1; tc <= t; tc++) {
        int n = inf.readInt();

        // 순열 검증: 각 값이 [1, n] 범위이고 중복이 없는지
        vector<int> p(n);
        vector<char> seen(n + 1, 0);
        for (int i = 0; i < n; i++) {
            p[i] = ouf.readInt(1, n, format("p[%d]", i + 1).c_str());
            if (seen[p[i]])
                quitf(_wa, "테스트 케이스 #%d: 출력된 배열이 1부터 %d까지의 올바른 순열이 아닙니다. (%d 중복)",
                      tc, n, p[i]);
            seen[p[i]] = 1;
        }

        long long user_sum = windowMedianSum(p);
        long long best = maxMedianSum(n);

        if (user_sum != best)
            quitf(_wa, "테스트 케이스 #%d: 메디안의 합이 최댓값이 아닙니다. (학생 제출 합: %lld, 최댓값: %lld)",
                  tc, user_sum, best);
    }

    if (!ouf.seekEof())
        quitf(_wa, "출력된 정수의 개수가 기대되는 개수보다 많습니다.");

    quitf(_ok, "정답입니다.");
}