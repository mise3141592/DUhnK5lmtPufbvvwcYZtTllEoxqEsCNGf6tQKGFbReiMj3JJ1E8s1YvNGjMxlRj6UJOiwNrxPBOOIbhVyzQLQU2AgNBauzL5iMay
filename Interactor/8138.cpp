#include "testlib.h"
#include <iostream>
#include <string>
using namespace std;
int main(int argc, char* argv[]) {
    registerInteraction(argc, argv);
    int secret = inf.readInt(1, 1000000, "secret");
    int queries = 0;
    const int max_queries = 25;
    while (true) {
        string token = ouf.readToken();
        if (token == "!") {
            int answer = ouf.readInt(1, 1000000, "answer");
            if (answer == secret) {
                quitf(_ok, "Correct! Guessed the number %d in %d queries.", secret, queries);
            } else {
                quitf(_wa, "Wrong answer: expected %d, but participant guessed %d", secret, answer);
            }
        } 
        else {
            int guess = stoi(token);
            queries++;
            if (queries > max_queries) {
                quitf(_wa, "Too many queries used (%d > %d)", queries, max_queries);
            }
            if (secret < guess) {
                cout << "<" << endl;
            } else {
                cout << ">=" << endl;
            }
        }
    }
    return 0;
}