#include <iostream>
#include <fstream>
using namespace std;

int main() {
    char outfile[] = "E01.wav";  //読み込むファイルの指定

    ifstream fin(outfile, ios::in | ios::binary);
    //  ファイルを開く
    //  ios::in は読み込み専用  ios::binary はバイナリ形式


    if (!fin) {
        cout << "ファイル file.txt が開けません";
        return 1;
    }
    //  ファイルが開けなかったときの対策

    int d;
    int el=1;
    bool infoflag = false;
    int i ;
    char n[88][400000];
    while (!fin.eof()) {  //ファイルの最後まで続ける
        fin.read((char*)&d, sizeof(char));
        i = d+858993664;
        cout << std::hex << i << " ";
        el++;
    }

    fin.close();  //ファイルを閉じる

    return 0;
}