#include "testlib.h"
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;

// 사용법: checker <input> <user_output> <expected_output>
int main(int argc, char* argv[]) {
    registerTestlibCmd(argc, argv);

    // ---- 입력 (1 <= d_i 보장) ----
    int n = inf.readInt();
    int m = inf.readInt();
    vector<ll> A(n), E(n);
    for (int i = 0; i < n; i++) {
        A[i] = inf.readLong();
        E[i] = A[i] + inf.readLong();
    }

    // ---- 최적값: expected_output의 첫 정수 ----
    int best = ans.readInt();

    // ---- 사용자 출력 ----
    int M = ouf.readInt(0, n, "M");
    if (M < best)
        quitf(_wa, "M이 최적이 아님: 기대값 %d, 출력값 %d", best, M);

    vector<int> J(n);
    vector<int> assigned;
    for (int i = 0; i < n; i++) {
        J[i] = ouf.readInt(-1, m, format("j[%d]", i + 1).c_str());
        if (J[i] == 0)
            quitf(_wa, "%d번 학생의 선생님 번호가 0임 (-1 또는 1..%d만 허용)", i + 1, m);
        if (J[i] != -1) assigned.push_back(i);
    }

    if ((int)assigned.size() != M)
        quitf(_wa, "배정된 학생 수 %d명이 출력한 M=%d과 다름", (int)assigned.size(), M);

    // ---- 선생님별 겹침 검사: [a, a+d) 반열린 구간 ----
    sort(assigned.begin(), assigned.end(), [&](int x, int y) {
        return J[x] != J[y] ? J[x] < J[y] : A[x] < A[y];
    });
    for (size_t k = 0; k + 1 < assigned.size(); k++) {
        int p = assigned[k], q = assigned[k + 1];
        if (J[p] == J[q] && E[p] > A[q])
            quitf(_wa, "%d번 선생님에게 %d번 학생 [%lld, %lld)과 %d번 학생 [%lld, %lld)이 겹쳐서 배정됨",
                  J[p], p + 1, A[p], E[p], q + 1, A[q], E[q]);
    }

    // 유효한 배정인데 최적값보다 많으면 정답 데이터가 틀린 것
    if (M > best)
        quitf(_fail, "참가자가 최적값보다 나은 유효한 답을 찾음: 기대값 %d, 출력값 %d", best, M);

    // 남은 토큰이 있으면 testlib이 자동으로 오답(PE) 처리
    quitf(_ok, "M = %d", M);
}