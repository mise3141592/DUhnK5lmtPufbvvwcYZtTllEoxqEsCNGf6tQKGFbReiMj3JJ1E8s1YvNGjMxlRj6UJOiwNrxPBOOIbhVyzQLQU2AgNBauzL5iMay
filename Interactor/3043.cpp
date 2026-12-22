#include "testlib.h"
#include <iostream>
#include <vector>
#include <string>

using namespace std;

// 방향 구조체 정의 (명령어, dy, dx, 현재 칸 벽 비트, 다음 칸 벽 비트)
struct Direction {
    string cmd;
    int dy, dx;
    int curr_bit, next_bit;
};

// 방향 정보: 위(1), 아래(2), 왼쪽(4), 오른쪽(8)
const Direction DIRS[4] = {
    {"up",    -1,  0, 1, 2},
    {"down",   1,  0, 2, 1},
    {"left",   0, -1, 4, 8},
    {"right",  0,  1, 8, 4}
};

int main(int argc, char* argv[]) {
    // testlib 인터랙터 초기화
    registerInteraction(argc, argv);

    // 1. 비밀 시나리오 데이터 읽기 (inf)
    int n = inf.readInt(2, 50, "n");
    int m = inf.readInt(2, 50, "m");
    int cat_y = inf.readInt(0, n - 1, "cat_y");
    int cat_x = inf.readInt(0, m - 1, "cat_x");

    vector<vector<int>> maze(n, vector<int>(m));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) {
            maze[i][j] = inf.readInt(0, 15, format("maze[%d][%d]", i, j));
        }
    }

    int bot_y = 0, bot_x = 0;
    int move_count = 0;
    const int battery_limit = 5000;

    // 초음파 센서 거리 계산 람다 함수
    auto get_distances = [&](int cy, int cx) {
        string res = "";
        for (int i = 0; i < 4; i++) {
            int dist = 0;
            int curr_y = cy, curr_x = cx;
            while (true) {
                // 1. 현재 칸 자체의 벽 체크
                if (maze[curr_y][curr_x] & DIRS[i].curr_bit) break;

                int ny = curr_y + DIRS[i].dy;
                int nx = curr_x + DIRS[i].dx;

                // 2. 격자 범위를 벗어나는 경우
                if (ny < 0 || ny >= n || nx < 0 || nx >= m) break;

                // 3. 진입할 다음 칸의 반대쪽 벽 체크
                if (maze[ny][nx] & DIRS[i].next_bit) break;

                dist++;
                curr_y = ny;
                curr_x = nx;
            }
            if (i > 0) res += " ";
            res += to_string(dist);
        }
        return res;
    };

    // 2. 학생 프로그램에게 미로의 크기 (n, m) 최초 송신
    cout << n << " " << m << endl;

    // 3. 인터랙션 루프
    while (true) {
        // 성공 조건 체크
        if (bot_y == cat_y && bot_x == cat_x) {
            cout << "Success" << endl;
            quitf(_ok, "Successfully rescued Jjas in %d moves.", move_count);
        }

        // 배터리 한계 체크
        if (move_count >= battery_limit) {
            cout << "No battery" << endl;
            quitf(_wa, "Battery limit exceeded (%d moves).", battery_limit);
        }

        // 초음파 센서 데이터 학생에게 전송
        string sensor_info = get_distances(bot_y, bot_x);
        cout << sensor_info << endl;

        // 학생 프로그램의 출력 읽기 (ouf)
        string command = ouf.readToken();

        bool valid_move = false;
        for (int i = 0; i < 4; i++) {
            if (command == DIRS[i].cmd) {
                // 현재 칸 벽 충돌 검사
                if (maze[bot_y][bot_x] & DIRS[i].curr_bit) {
                    quitf(_wa, "Crashed into the %s wall (Current cell blocked).", DIRS[i].cmd.c_str());
                }

                int ny = bot_y + DIRS[i].dy;
                int nx = bot_x + DIRS[i].dx;

                // 맵 이탈 검사
                if (ny < 0 || ny >= n || nx < 0 || nx >= m) {
                    quitf(_wa, "Crashed into the %s wall (Out of bounds).", DIRS[i].cmd.c_str());
                }

                // 다음 칸 벽 충돌 검사
                if (maze[ny][nx] & DIRS[i].next_bit) {
                    quitf(_wa, "Crashed into the %s wall (Next cell blocked).", DIRS[i].cmd.c_str());
                }

                // 정상 이동 처리
                bot_y = ny;
                bot_x = nx;
                move_count++;
                valid_move = true;
                break;
            }
        }

        if (!valid_move) {
            quitf(_wa, "Invalid command '%s'.", command.c_str());
        }
    }

    return 0;
}