#include "testlib.h"
#include <string>

using namespace std;

/*
 * 입력(inf) : 퍼즐 번호 n
 * 정답(ans) : 기준 출력 (드라이버와 같은 형식)
 *               True 6
 *               5 15 20          <- 금/은/동 컷은 여기 값만 신뢰한다
 * 학생(ouf) : 드라이버 출력
 *               True 6           <- 512 달성 여부, 이동 횟수
 *               5 15 20          <- 금/은/동 컷 (ans와 일치해야 함)
 *
 * 점수: 금 10 / 은 5 / 동 3, 미클리어·규칙 위반·동메달 컷 초과는 틀렸습니다.
 */
int main(int argc, char *argv[]) {
    registerTestlibCmd(argc, argv);

    int n = inf.readInt();

    // ---- 정답 파일 ----
    string aRes = ans.readToken();
    int aMoves = ans.readInt();
    int G = ans.readInt();
    int S = ans.readInt();
    int B = ans.readInt();
    (void)aMoves;
    if (aRes != "True" && aRes != "False")
        quitf(_fail, "puzzle %d: bad answer file", n);
    if (!(1 <= G && G <= S && S <= B))
        quitf(_fail, "puzzle %d: bad cuts in answer file (%d %d %d)", n, G, S, B);
    int RATIO = 1;
    if (G>=31) {RATIO = 2;}
    // ---- 학생 출력 ----
    string res = ouf.readToken();
    if (res != "True" && res != "False")
        quitf(_pe, "expected True/False, found '%s'", compress(res).c_str());
    int moves = ouf.readInt(0, 1000000, "moves");
    int g = ouf.readInt(0, 1000000, "gold cut");
    int s = ouf.readInt(0, 1000000, "silver cut");
    int b = ouf.readInt(0, 1000000, "bronze cut");
    if (!ouf.seekEof())
        quitf(_pe, "extra output after the result");

    if (g != G || s != S || b != B)
        quitf(_wa, "puzzle %d: cut mismatch (%d %d %d) vs expected (%d %d %d)",
              n, g, s, b, G, S, B);

    if (res == "False")
        quitf(_wa, "puzzle %d: not cleared (invalid move, move limit exceeded, or no 512), moves=%d",
              n, moves);

    if (moves < 1 || moves > B)
        quitf(_wa, "puzzle %d: moves=%d exceeds bronze cut %d", n, moves, B);

    if (moves <= G)
        quitp(10.0 * RATIO, "puzzle %d: GOLD (moves=%d <= %d)", n, moves, G);
    if (moves <= S)
        quitp(5.0 * RATIO, "puzzle %d: SILVER (moves=%d <= %d)", n, moves, S);
    quitp(3.0 * RATIO, "puzzle %d: BRONZE (moves=%d <= %d)", n, moves, B);
}