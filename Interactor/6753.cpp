#include "testlib.h"
#include <bits/stdc++.h>
using namespace std;

/*
 * 2048 인터랙터 (testlib)
 *
 * inf : 비밀 시나리오 (테스트케이스 입력 파일)
 *       - 공백/개행으로 구분된 음이 아닌 정수열
 *       - "2 블록 생성" 이벤트마다 정수 하나를 꺼내, (현재 빈 칸 수)로 나눈 나머지번째
 *         빈 칸(칸 번호 오름차순)에 2를 생성한다.
 *       - 필요한 개수 = (성공한 이동 횟수 + 1). 넉넉하게(예: 20000개 이상) 넣을 것.
 * ouf : 참가자 출력 (UP / DOWN / LEFT / RIGHT)
 * cout: 참가자에게 보내는 응답 (생성 칸 번호 1~16, 종료 시 -1)
 *
 * 점수 : 게임 종료 시점의 최댓값 블록. 단, 8 이하이면 0점. quitp(점수)로 반환.
 */

int board[16]; // 0 = 빈 칸

vector<int> secret;
size_t sidx = 0;

int nextChoice(int n) {
    if (sidx >= secret.size())
        quitf(_fail, "secret sequence exhausted");
    return (int)(secret[sidx++] % n);
}

// 새 블록(2) 생성. 빈 칸이 없으면 -1을 보내고 false.
bool spawn() {
    vector<int> cells;
    for (int i = 0; i < 16; i++)
        if (board[i] == 0) cells.push_back(i);
    if (cells.empty()) {
        cout << -1 << endl;
        return false;
    }
    int pos = cells[nextChoice((int)cells.size())];
    board[pos] = 2;
    cout << pos + 1 << endl;
    return true;
}

// 길이 4 배열을 index 0 쪽으로 밀며 한 번씩만 합침
void compressMerge(int line[4]) {
    int vals[4], n = 0;
    for (int i = 0; i < 4; i++)
        if (line[i]) vals[n++] = line[i];
    int res[4] = {0, 0, 0, 0}, m = 0;
    for (int i = 0; i < n;) {
        if (i + 1 < n && vals[i] == vals[i + 1]) {
            res[m++] = vals[i] * 2;
            i += 2;
        } else {
            res[m++] = vals[i];
            i += 1;
        }
    }
    for (int i = 0; i < 4; i++) line[i] = res[i];
}

// dir: 0=UP 1=DOWN 2=LEFT 3=RIGHT. 보드가 바뀌면 true.
bool applyMove(int dir) {
    bool changed = false;
    for (int i = 0; i < 4; i++) {
        int idx[4];
        for (int k = 0; k < 4; k++) {
            switch (dir) {
                case 0: idx[k] = 4 * k + i; break;        // UP   : 위가 index 0
                case 1: idx[k] = 4 * (3 - k) + i; break;  // DOWN : 아래가 index 0
                case 2: idx[k] = 4 * i + k; break;        // LEFT : 왼쪽이 index 0
                default: idx[k] = 4 * i + (3 - k); break; // RIGHT: 오른쪽이 index 0
            }
        }
        int line[4], orig[4];
        for (int k = 0; k < 4; k++) orig[k] = line[k] = board[idx[k]];
        compressMerge(line);
        for (int k = 0; k < 4; k++) {
            if (line[k] != orig[k]) changed = true;
            board[idx[k]] = line[k];
        }
    }
    return changed;
}

int main(int argc, char* argv[]) {
    registerInteraction(argc, argv);

    // 비밀 시나리오 읽기
    while (!inf.seekEof()) secret.push_back(inf.readInt(0, INT_MAX));

    // 게임 시작: 블록 1개 생성
    spawn();

    while (true) {
        if (ouf.seekEof())
            quitf(_wa, "unexpected EOF from solution");
        string mv = ouf.readToken();

        int dir = -1;
        if (mv == "UP") dir = 0;
        else if (mv == "DOWN") dir = 1;
        else if (mv == "LEFT") dir = 2;
        else if (mv == "RIGHT") dir = 3;

        if (dir == -1) { // 잘못된 문자열 -> 게임 종료
            cout << -1 << endl;
            break;
        }
        if (!applyMove(dir)) { // 이동 불가 -> 게임 종료
            cout << -1 << endl;
            break;
        }
        if (!spawn()) break; // 빈 칸 없음 -> spawn 내부에서 -1 출력
    }

    int score = *max_element(board, board + 16);
    if (score <= 8) score = 0;

    quitp(score, "max tile = %d", score);
}