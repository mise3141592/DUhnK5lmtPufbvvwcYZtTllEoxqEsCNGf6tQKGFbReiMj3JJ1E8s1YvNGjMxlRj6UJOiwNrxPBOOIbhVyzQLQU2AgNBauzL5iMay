#include "testlib.h"
#include <iostream>
#include <random>
#include <cmath>

int main(int argc, char* argv[]) {
    // testlib 초기화
    setName("Robot archery target score generator");
    registerTestlibCmd(argc, argv);

    // 1. 시드는 반드시 하드웨어 언더라인 난수 생성기(std::random_device) 사용
    std::random_device rd;
    std::mt19937_64 gen(rd());

    // 2. [0, 1) 구간에서 double 부동소수점 정밀도를 최대로 보장하는 난수 추출
    double u = std::generate_canonical<double, std::numeric_limits<double>::digits>(gen);

    // u가 극단적으로 0에 가까워 ln(0) 산출로 인한 INF 방지 (언더플로우 극미 확률 대비)
    if (u <= 0.0) {
        u = std::numeric_limits<double>::denorm_min();
    }

    // 3. 로그 스케일 역변환 계산
    // 10점 명중 확률 p10 = 0.9963 -> 10점 밖 확률 = 0.0037
    const double k = -std::log(0.0037); // ≈ 5.599422459331948
    
    // M^2 = (R / r1)^2 = -ln(u) / k
    double m_squared = -std::log(u) / k;
    double m = std::sqrt(m_squared);

    // 4. 점수 판정 (0 ~ 10점)
    int score = 0;
    if (m < 10.0) {
        score = 10 - static_cast<int>(std::floor(m));
    } else {
        score = 0; // m >= 10 (0점 빗나감)
    }

    // 5. quitp(점수, ...) 로 스페셜 저지 결과 반환
    quitp(score, "Generated target score: %d (m = %.12f)", score, m);

    return 0;
}