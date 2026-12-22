#include "testlib.h"
#include <iostream>
#include <vector>

using namespace std;

const int ABSOLUTE_MAX_QUERIES = 10000; // 채점 강제 중단 기준

int main(int argc, char* argv[]) {
    // testlib 인터랙터 초기화
    registerInteraction(argc, argv);

    // inf 파일(비밀 시나리오 입력)에서 n과 k 읽기
    int n = inf.readInt();
    int k = inf.readInt();

    // 비밀 배열 읽기
    vector<int> secret_array(n);
    for (int i = 0; i < n; i++) {
        secret_array[i] = inf.readInt();
    }

    // 학생 프로그램에게 최초 n, k 송신 (std::endl을 통해 자동 플러시 보장)
    cout << n << " " << k << endl;

    int current_idx = 0;
    int query_count = 0;

    // 인터랙션 루프 개시
    while (current_idx < n) {
        // ouf가 끝났는지 확인 (프로그램이 중간에 종료된 경우)
        if (ouf.seekEof()) {
            quitf(_wa, "오답 (Wrong Answer): 나의 프로그램이 정답을 다 찾기 전에 종료되었습니다.");
        }

        query_count++;
        
        // 질문 횟수가 10,000을 초과한 경우 채점 중단 및 0점 처리
        if (query_count > ABSOLUTE_MAX_QUERIES) {
            quitp(0.0, "오답 (Wrong Answer): 질문 횟수 제한(10000회)을 초과하여 채점이 중단되었습니다. (%d회)", query_count);
        }

        // 학생 프로그램으로부터 질문(x) 입력받기
        int x = ouf.readInt();

        // 질문 범위 검증 (1 <= x <= k)
        if (x < 1 || x > k) {
            quitf(_wa, "오답 (Wrong Answer): 질문 범위 초과 (1 <= x <= %d 범위를 벗어난 %d 입력)", k, x);
        }

        // 비밀 숫자와 비교 후 응답 전송
        int target = secret_array[current_idx];
        if (target > x) {
            cout << ">" << endl;
        } else if (target < x) {
            cout << "<" << endl;
        } else {
            cout << "=" << endl;
            current_idx++; // 정답을 맞췄으므로 다음 숫자로 이동
        }
    }

    // 최종 정답 도달 시 질문 횟수(Q)에 따른 점수 산정
    double score = 0.0;
    if (query_count <= 2600) {
        score = 200.0;
    } else if (query_count <= 3000) {
        score = -0.5 * query_count + 1500.0;
    } else if (query_count <= 10000) {
        score = 0.0;
    }

    // quitp 함수를 사용하여 부분 점수 반환
    quitp(score, "정답입니다! 사용한 질문 횟수: %d회, 획득 점수: %.1f점", query_count, score);
    return 0;
}