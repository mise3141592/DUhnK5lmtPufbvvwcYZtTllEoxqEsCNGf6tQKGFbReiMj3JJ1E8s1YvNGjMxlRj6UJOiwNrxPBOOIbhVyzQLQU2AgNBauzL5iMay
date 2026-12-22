#include "testlib.h"
#include <cmath>

int main(int argc, char* argv[]) {
    // testlib 초기화
    setName("Compare floating point numbers with absolute or relative error <= 1e-6");
    registerTestlibCmd(argc, argv);

    // ans(정답 데이터)와 ouf(사용자 출력 데이터)에서 실수를 읽어옴
    double expected = ans.readDouble();
    double user = ouf.readDouble();

    // 두 값의 차이 (절대 오차)
    double doubleDiff = std::abs(user - expected);

    // 절대 오차 <= 1e-6 또는 상대 오차 <= 1e-6 검증
    // 상대 오차 계산 시 0으로 나누는 상황 방지: expected == 0일 때는 절대 오차로만 평가
    if (doubleDiff <= 1e-6 || (expected != 0.0 && doubleDiff / std::abs(expected) <= 1e-6)) {
        quitf(_ok, "output is correct: expected %.10f, found %.10f", expected, user);
    } else {
        quitf(_wa, "expected %.10f, found %.10f, diff %.10f", expected, user, doubleDiff);
    }
}