#include "testlib.h"
#include <vector>
#include <cstdlib>
using namespace std;

// N-리트냥이 checker: N pieces (rook + bishop + knight) on an N x N board, none attacking another.
// Output: N lines, the i-th line is the column (1..N) of the piece in row i.
int main(int argc, char* argv[]) {
    registerTestlibCmd(argc, argv);
    int n = inf.readInt();

    vector<int> c(n);
    vector<char> usedCol(n + 1, 0), diagA(2 * n + 1, 0), diagB(2 * n + 1, 0);
    for (int i = 0; i < n; i++) {
        c[i] = ouf.readInt(1, n, format("column of row %d", i + 1));
        int r = i + 1;
        if (usedCol[c[i]])
            quitf(_wa, "row %d: column %d is already used (rook attack)", r, c[i]);
        usedCol[c[i]] = 1;
        if (diagA[r + c[i]])
            quitf(_wa, "row %d, column %d: another piece on the same anti-diagonal (bishop attack)", r, c[i]);
        diagA[r + c[i]] = 1;
        if (diagB[r - c[i] + n])
            quitf(_wa, "row %d, column %d: another piece on the same diagonal (bishop attack)", r, c[i]);
        diagB[r - c[i] + n] = 1;
    }
    if (!ouf.seekEof())
        quitf(_wa, "extra output after %d lines", n);

    // knight: rows differ by 1 and columns by 2, or rows by 2 and columns by 1
    for (int i = 0; i < n; i++) {
        if (i + 1 < n && abs(c[i] - c[i + 1]) == 2)
            quitf(_wa, "knight attack between row %d (col %d) and row %d (col %d)", i + 1, c[i], i + 2, c[i + 1]);
        if (i + 2 < n && abs(c[i] - c[i + 2]) == 1)
            quitf(_wa, "knight attack between row %d (col %d) and row %d (col %d)", i + 1, c[i], i + 3, c[i + 2]);
    }
    quitf(_ok, "N = %d, valid placement", n);
}