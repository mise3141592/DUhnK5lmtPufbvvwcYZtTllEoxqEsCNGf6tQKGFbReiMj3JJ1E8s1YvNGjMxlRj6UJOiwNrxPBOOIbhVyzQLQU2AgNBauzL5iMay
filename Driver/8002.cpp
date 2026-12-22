#include <bits/stdc++.h>
using namespace std;
int main(){
    int n,x,y;
    cin>>n;
    vector<int> A(n);
    for (int i=0;i<n;i++){cin>>A[i];}
    cin>>x>>y;
    cout<<bigPI(A)<<"\n";
    swap(x,y);
    cout<<x<<" "<<y<<"\n";
    return 0;
}