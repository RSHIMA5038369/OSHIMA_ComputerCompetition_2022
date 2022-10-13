#include <vector>
#include <queue>
#include <string>
#include<sstream>
#include <unordered_map>
#include <cmath>
#include <cstdio>
#include<cstdlib>
#include <set>
#include <iomanip>
#include<array>
#include<iostream>
#include<iomanip>
#include<fstream>
#include<chrono>
#include<conio.h>
#include<future>
#include<omp.h>
#include<ppl.h>

#define CANDIDATE_NUM 2
#define DIVIDE_NUM 3
#define L_NUM 2
#define F_NUM 44
#define REPEAT_NUM 20
#define FROM_FILE true
std::vector<std::vector<float>> pSx;
std::vector<std::vector<int>> psorts;
std::vector<std::vector<std::vector<std::vector<float>>>> Sxs;
std::vector<std::vector<std::vector<std::vector<int>>>> sorts;
int target = 0;
float min = 2.1f;      //ここの調整次第でどうなるか//minの奴の設定の見直し

//札のソートで使う関数
struct CompareString
{
    bool operator()(std::string const& ln, std::string const& rn) const
    {
        if (ln < rn)
            return true;
        else if (ln > rn)
            return false;
        //一致したとき
        return false;
    }
};

class Node
{
private:
    std::vector<std::vector<float>> _state; //問題のスペクトルグラムの値
    std::vector<std::vector<int>> _psorts;  //問題のスペクトルグラムのピークの場所
    float _cost=0;                          //評価値
    int _tag = target;                           //比べる場所
    int _divide_num;                        //重ねあわされている数
    std::set<std::string, CompareString> _select;   //これまでに選択している札
public:
    Node(std::vector<std::vector<float>> state, std::vector<std::vector<int>> psorts, int divide_num, std::set<std::string, CompareString> select) : _state(state),_psorts(psorts),_divide_num(divide_num),_select(select)
    {

    }

    Node(std::vector<std::vector<float>> state, std::vector<std::vector<int>> psorts, int divide_num, std::set<std::string, CompareString> select,int tag,float cost) : _state(state), _psorts(psorts), _divide_num(divide_num), _select(select), _tag(tag), _cost(cost)
    {

    }

    inline std::vector<std::shared_ptr<Node>> calc_node_info(int l,int f,float min, std::unordered_map<std::string, int> check_combo)  //次のノードを計算する
    {
        std::vector<std::shared_ptr<Node>> next;
        next.reserve(30);
        std::stringstream fz;
        fz << std::setfill('0')<<std::setw(2)<<f;
        std::cout << l << fz.str() << ":start\n";
        
        int statesize = _state.size();
        int piecetsize = Sxs[l][f].size();
        int sortssize = sorts[l][f].size();
        for (int j = 0;j < piecetsize;++j)
        {
            if (piecetsize + 1 <= j - _tag + statesize)//-(_psorts.size()/8))  //札の長さが問題の長さよりも長い場合対象外とする
            {
                //std::cout << piecetsize << ":" << pSx.size() << "\n";
                //std::cout <<j<< ":break\n";
                break;
            }
            std::string tmps = "";
            std::set<std::string, CompareString> tmpselect=_select;
            tmpselect.insert(std::to_string(l) + fz.str() + ":" + std::to_string(j));
            for (auto s : tmpselect)
            {
                tmps += s;
            }
            if (check_combo.count(tmps) != 0)   //これまでの探索の中に探索中の札の組み合わせがあった場合探索しない
                continue;
            bool flag = true;
            int sumdif = 0;
            for (int tag = 0;tag < statesize;++tag)
            {
                //std::cout << statesize << "\n";
                if (j - _tag + tag < 0)
                {
                    //std::cout << j - _tag + tag << "\n";
                    flag = false;
                    break;
                }
                else if (piecetsize <= j - _tag + tag || statesize <= tag)
                {
                    //std::cout << "tag:" << tag << "\n";
                    flag = false;
                    break;
                }
                //std::cout << sorts[l][f][j-_tag+tag].size();
                int mount_num = _psorts[tag].size();    //問題のピークの数を取得
                int dif = 0;
                for (int k = 0;k < sorts[l][f][j - _tag + tag].size();++k)   //2分探索でピークの位置が最も小さくなるもので計算し、対象外にするかどうかを判断
                {
                    int right = mount_num - 1;
                    int left = 0;
                    int aim = sorts[l][f][j - _tag + tag][k];
                    //std::cout << dif << "\n";
                    while (left <= right)
                    {
                        int middle = (left + right) / 2;
                        if (_psorts[tag][middle] == aim)
                            break;
                        else if (_psorts[tag][middle] <= aim)
                        {
                            left = middle + 1;
                        }
                        else
                        {
                            right = middle - 1;
                        }
                    }
                    if (left <= right)
                        dif += 0;
                    else if (right < 0)
                        dif = dif + std::abs(_psorts[tag][0] - aim);
                    else if (left == mount_num)
                        dif = dif + std::abs(_psorts[tag][mount_num - 1] - aim);
                    else 
                    {
                        if (std::abs(_psorts[tag][right] - aim) >= std::abs(_psorts[tag][left] - aim))
                            dif = dif + (std::abs(_psorts[tag][left] - aim));
                        else
                            dif = dif + (std::abs(_psorts[tag][right] - aim));
                    }
                    //sumdif += dif;
                    if (dif > min * sorts[l][f][j - _tag + tag].size())
                    {
                        flag = false;
                        break;
                    }
                    //std::cout << min << "\n";
                    //dif = 0;    //ここら辺はいじれるかも
                }
                sumdif += dif;
                if (flag == false)
                    break;

            }
            if (flag == true)
            {
                auto state = calc_state(l, f, j, Sxs);  //選んだ札のスペクトルグラムを重ね合わせる
                std::cout << "(" << l <<","<< f <<","<<j << ")\n";
                std::shared_ptr<Node> tmp(new Node(state, _psorts, _divide_num - 1, tmpselect, _tag, calc_evaluation(state)+sumdif));
                //std::cout << "cost:" << tmp->get_cost() << "\n";//コストの極小値をとる?
                next.push_back(tmp);    //次ノードに追加
            }
        }
        std::cout << l << fz.str() << ":end\n";
        return next;
    }
    
    inline std::vector<std::vector<float>> calc_state(int l,int f,int j, std::vector<std::vector<std::vector<std::vector<float>>>> Sxs)//選んだ札のスペクトルと重ね合わせ
    {
        auto state = _state;
        int stsize = state.size();
        int piecetsize = Sxs[l][f].size();
//#pragma omp parallel for
        for (int tag = 0;tag < stsize;++tag)
        {
            if (j - _tag + tag < 0)
                continue;
            else if (j - _tag + tag >= piecetsize)
            {
                break;
            }
            for (int x = 0;x < state[tag].size();++x)
            {
                if (x >= Sxs[l][f][j - _tag + tag].size())
                    break;
                state[tag][x] = _state[tag][x] - Sxs[l][f][j - _tag + tag][x];
            }
        }
        return state;
    }

    inline float calc_evaluation(std::vector<std::vector<float>> state) //評価値の計算
    {
        float tm = 0;
        int mcount = 0;
        int stsize = state.size();
//#pragma omp parallel for
        for (int tag = 0; tag < stsize;++tag)
        {
            for (int x = 0;x < state[tag].size();++x)
            {
                tm += std::abs(state[tag][x]);
                if (state[tag][x] < 0)
                {
                    //std::cout << "kasan\n";
                    mcount += 2;
                }
            }
        }
        tm += mcount;
        return tm;          
    }

    std::vector<std::shared_ptr<Node>> appendnode(float min, std::unordered_map<std::string, int> check_combo)  //ノードの追加
    {
        std::vector<std::shared_ptr<Node>> next_node;
        //std::vector<std::shared_ptr<Node>> next_node2;
        next_node.reserve(2000);
        //auto func = &Node::calc_node_info;
        //std::vector<std::future<std::vector<std::shared_ptr<Node>>>> futures;
        std::chrono::system_clock::time_point  start, end;
        start = std::chrono::system_clock::now(); // 計測開始時間
        /*int lj = 0;
        int le = 1;*/
//        #pragma omp parallel sections num_threads(2)//pplを使う、openmpをもっと調べる？
//        {
//            #pragma omp section
//            {
////#pragma omp section
//                for (int f = 0;f < F_NUM;++f)
//                {
//                    bool skip = false;
//                    std::stringstream ss;
//                    ss << std::setfill('0') << std::setw(2) << f;
//                    for (auto s : _select)
//                    {
//                        //std::cout << s << "\n";
//                        if (s.compare(1, 2, ss.str()) == 0)
//                        {
//                            std::cout << "skip\n";
//                            skip = true;
//                            break;
//                        }
//                    }
//                    if (skip == true)
//                        continue;
//                    //futures.emplace_back(std::async(std::launch::async,[=](){ return calc_node_info(l,f,min,check_combo); }));
//                    for (auto s : calc_node_info(lj, f, min, check_combo))
//                    {
//                        //std::cout << s->get_cost() << "\n";
//                        next_node.emplace_back(s);
//                    }
//                    //std::cout << "original:" << next_node.size() << "\n";
//                }
//            }
//
//            #pragma omp section
//            {
//                for (int f = 0;f < F_NUM;++f)
//                {
//                    bool skip = false;
//                    std::stringstream ss;
//                    ss << std::setfill('0') << std::setw(2) << f;
//                    for (auto s : _select)
//                    {
//                        //std::cout << s << "\n";
//                        if (s.compare(1, 2, ss.str()) == 0)
//                        {
//                            std::cout << "skip\n";
//                            skip = true;
//                            break;
//                        }
//                    }
//                    if (skip == true)
//                        continue;
//                    //futures.emplace_back(std::async(std::launch::async,[=](){ return calc_node_info(l,f,min,check_combo); }));
//                    for (auto s : calc_node_info(le, f, min, check_combo))
//                    {
//                        //std::cout << s->get_cost() << "\n";
//                        next_node.emplace_back(s);
//                    }
//                    //std::cout << "original:" << next_node.size() << "\n";
//                }
//            }
//            
//        }
        /*for (auto s : next_node2)
            next_node.emplace_back(s);*/

//#pragma omp parallel for num_threads(2)
        for (int l = 0;l < L_NUM;++l)
        {
//#pragma omp parallel for
            for (int f = 0;f < F_NUM;++f)
            {
                bool skip = false;
                std::stringstream ss;
                ss << std::setfill('0') << std::setw(2) << f;
                for (auto s : _select)
                {
                    //std::cout << s << "\n";
                    if (s.compare(1, 2, ss.str())==0)
                    {
                        std::cout << "skip\n";
                        skip = true;
                        break;
                    }
                }
                if (skip == true)
                    continue;
                //futures.emplace_back(std::async(std::launch::async,[=](){ return calc_node_info(l,f,min,check_combo); }));
                for (auto s : calc_node_info(l, f, min, check_combo))
                {
                    next_node.emplace_back(s);
                }
                //std::cout << "original:" << next_node.size() << "\n";
            }
        }
        // 処理
        end = std::chrono::system_clock::now();  // 計測終了時間
        double elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(end - start).count(); //処理に要した時間をミリ秒に変換
        std::cout << "time:" << elapsed << "\n";
        /*std::cin.get();
        std::cin.get();*/
        //for (auto& fut : futures)
        //{
        //    auto st = fut.wait_for(std::chrono::seconds(2));
        //    if (st == std::future_status::ready)
        //    {
        //        for (auto res : fut.get())
        //        {
        //            next_node.emplace_back(res);
        //            //std::cin.get();
        //        }
        //    }
        //}
        return next_node;
    }
    float get_cost() const
    {
        return _cost;
    }
    std::set<std::string, CompareString> get_select() const
    {
        return _select;
    }
    int get_divide_num() const
    {
        return _divide_num;
    }

	
};
//openlistで用いるstd::setの比較用構造体
struct CompareNode
{
    bool operator()(std::shared_ptr<Node> const& ln, std::shared_ptr<Node> const& rn) const
    {
        if (ln->get_cost() < rn->get_cost())
            return true;
        else if (ln->get_cost() > rn->get_cost())
            return false;
        //一致したとき
        return false;
    }
};

//ファイルからスペクトルグラムを読み取り
inline std::vector<std::vector<float>> read_spectrogram(int count)
{
    std::string lang = "";
    if (count < F_NUM)
    {
        lang = "J";
    }
    else if (count < F_NUM * L_NUM)
    {
        count -= F_NUM;
        lang = "E";
    }
    else
    {
        count = 1;
        lang = "P";
    }
    int k = 0;
    std::vector<std::vector<float>> Sx;
    std::string preface= "..\\Spectrograms\\" + lang;
    while (true)
    {
        std::ifstream readfile;
        std::string line;
        readfile.open(preface + std::to_string(count) + "_" + std::to_string(k) + ".txt");
        if (readfile.fail())
        {
            break;
        }
        //Sx.resize(k + 1);
        //std::cout << "..\\pythonAstar\\Spectrograms\\" + lang + std::to_string(count) + "_" + std::to_string(k) + ".txt" << readfile.fail() << "\n";
        std::vector<float> lines;
        while (std::getline(readfile, line)) 
        {
            //Sx.emplace_back([std::stof(line)]);
            lines.emplace_back(std::stof(line));
        }
        Sx.emplace_back(lines);
        ++k;
        readfile.close();
    }
    return Sx;
}

//ピークの位置を検出
inline std::vector<std::vector<int>> grad_nsort(std::vector<std::vector<float>> check,int num,int count)//setを使うと早いかも
{
    std::vector<std::vector<float>> grad(check.size());
    for (int i = 0;i < check.size();++i)
    {
        for (int j = 0;j < check[i].size()-1;++j)
        {
            grad[i].emplace_back(check[i][j + 1] - check[i][j]);
        }
    }
    std::vector<std::vector<int>> gradn(check.size());
    std::vector<std::vector<int>> gradsort(check.size());
    for (int i = 0;i < grad.size();++i)
    {
        for (int j = 0;j < grad[i].size()-1;++j)
        {
            if (grad[i][j] >= 0 && grad[i][j + 1] < 0)
            {
                gradn[i].emplace_back(j + 1);//もう一つ入れるときに整列したものを入れるやつを追加してやるといいかも
                /*for (int k = 0;k < gradsort[i].size();++k)
                {
                    if (check[i][gradsort[i][k]] <= j + 1)
                    {
                        gradsort[i].insert(gradsort[i].begin()+k, j + 1);
                        break;
                    }
                }
                if (gradsort[i].size() == 0)
                    gradsort[i].emplace_back(j + 1);*/
            }
        }
    }
    if (count == (L_NUM * F_NUM))
    {
        return gradn;//個数制限する?
    }
    std::vector<std::vector<int>> gradnsort(check.size());
    for (int i = 0;i < gradn.size();++i)
    {
        if (num < 0)
        {
            num = gradn[i].size();
        }
        for (int t = 0;t < num;++t)
        {
            int max = gradn[i][0];
            int nn = 0;
            int maxnn = 0;
            for (auto j:gradn[i])
            {
                if (check[i][j] > check[i][max])
                {
                    max = j;
                    maxnn = nn;
                }
                ++nn;
            }
            gradnsort[i].emplace_back(max);
            gradn[i].erase(gradn[i].begin() + maxnn);
        }
    }
    return gradnsort;
}

void fourier(int count)  //スペクトルやピークを取得する
{
    std::vector<std::vector<float>> Sx(read_spectrogram(count));
    std::vector<std::vector<int>> grad(grad_nsort(Sx, 10,count));
    if (count / F_NUM >= L_NUM)
    {
        pSx=Sx;
        psorts=grad;
    }
    else
    {
        Sxs[count / F_NUM].emplace_back(Sx);
        sorts[count / F_NUM].emplace_back(grad);
    }
    std::cout << count << "\n";
}

void display_selects(std::shared_ptr<Node> best)    //選択札表示用
{
    for (auto s : best->get_select())
    {
        char lang='E';
        if (s[0] == '0')
            lang = 'J';
        std::stringstream fz;
        fz << std::setfill('0') << std::setw(2) << std::stoi(s.substr(1, 2)) + 1;
        std::cout << "\"" <<lang<<fz.str()<<s.substr(3,s.size()-1)<< "\""<<" ";
    }
    std::cout << "\n";
}

void format_to_answer(std::shared_ptr<Node> best)//問題idごとに答えのファイルを分けたい
{
    std::string answer = "[";
    int select_max = best->get_select().size();
    int count = 0;
    for (auto s : best->get_select())
    {
        count++;
        std::stringstream fz;
        fz << std::setfill('0') << std::setw(2) << std::stoi(s.substr(1, 2)) + 1;
        answer=answer+"\\\""+fz.str()+"\\\"";
        if (count==select_max)
        {
            answer += "]";
            break;
        }
        answer += ",";
    }
    std::ofstream writing_file;
    std::string filename = "answer.txt";
    writing_file.open(filename, std::ios::out);
    writing_file << answer;
    writing_file.close();
}

//いくつかまとめて札を追加
void some_appends(std::set<std::shared_ptr<Node>, CompareNode> op, std::set<std::shared_ptr<Node>, CompareNode> selectlist, std::unordered_map<std::string, int> check_combination)
{
    auto openlist = op;
    int repeat_max = REPEAT_NUM;
    //std::shared_ptr<Node> fnode;
    int l = 0, f = 0, j = 0;
    while (true)
    {
        std::shared_ptr<Node> stp = *(openlist.begin());
        int repeat_num = 0;
        while(openlist.size()>0)
        {
            std::shared_ptr<Node> final_node = *(openlist.begin()++);//koko?
            display_selects(final_node);
            if (final_node == stp)
            {
                openlist.erase(final_node);
                continue;
            }
                
            bool is_exist = true;
            std::string s;
            for (auto ss : final_node->get_select())//koko
            {
                bool is_same = false;
                for (auto check_str : stp->get_select())
                {
                    if (check_str == ss)
                    {
                        is_same = true;
                        continue;
                    }
                    is_same = false;
                    s = ss;
                }
                if (!is_same)
                {
                    is_exist = false;
                    break;
                }
            }
            if (is_exist)
            {
                openlist.erase(final_node);
                continue;
            }
                
            //std::cout << "aaa";
            for (auto select : final_node->get_select())
            {
                s = select;
            }
            std::string str;
            str = s[0];
            l = std::stoi(str);
            str = s.substr(1, 2);
            f = std::stoi(str);
            str = s.substr(4, 3);
            j = std::stoi(str);
            std::set<std::string, CompareString> tmpselect = stp->get_select();
            std::stringstream fz;
            fz << std::setfill('0') << std::setw(2) << f;
            bool equalflag = false;
            for (auto selects : stp->get_select())
            {
                if (selects.substr(1, 2) == fz.str())
                {
                    equalflag = true;
                }
            }
            if (equalflag == true)
            {
                openlist.erase(final_node);
                continue;
            }
                
            repeat_num++;
            tmpselect.insert(std::to_string(l) + fz.str() + ":" + std::to_string(j));
            auto state = final_node->calc_state(l, f, j, Sxs);
            std::shared_ptr<Node> tmp(new Node(state, psorts, stp->get_divide_num() - 1, tmpselect, target, stp->calc_evaluation(state)));
            stp = tmp;
            openlist.erase(final_node);
            if (stp->get_divide_num() == 0)
                break;
            if (repeat_num == repeat_max)
                break;
        }
        if (stp->get_divide_num() == 0)
        {
            selectlist.insert(stp);
            std::string fs = "";
            for (auto ss : stp->get_select())
            {
                fs += ss;
                //std::cout << s<<"\n";
            }
            check_combination[fs] = 1;
            for (auto p : selectlist)
            {
                std::cout << "candidate:";
                display_selects(p);
            }
            break;
        }
        openlist.clear();//もったいないかも
        for (auto st : stp->appendnode(min, check_combination)) //ありそうな札を探索して追加
        {
            openlist.insert(st);
        }
    }
    format_to_answer(*(selectlist.begin()));
    
}

//mainの関数
void Astar(int divide_num)
{
	int canditate_num = CANDIDATE_NUM;
    std::cout << "c++:A*" << std::endl;
    std::set<std::string, CompareString> ini;
    std::unordered_map<std::string, int> check_combination;    //組み合わせ確認用リスト
    std::shared_ptr<Node> node(new Node(pSx, psorts, divide_num, ini));   //初期ノードの生成
    std::set<std::shared_ptr<Node>, CompareNode> openlist;
    std::set<std::shared_ptr<Node>, CompareNode> selectlist;
    for (auto st : node->appendnode(min, check_combination)) //ありそうな札を探索して追加
    {
        openlist.insert(st);
    }
    /*for (auto dis : openlist)
    {
        display_selects(dis);
    }*/
    //std::cin.get();
    //std::cout << "end.open";
    some_appends(openlist,selectlist,check_combination);
    for (auto dis : selectlist)
    {
        display_selects(dis);
    }
    //std::cin.get();
    //return;
    std::cout << openlist.size() << "\n";
    while (openlist.size() > 0)
    {
        //std::cout << "a\n";
        std::shared_ptr<Node> p = *(openlist.begin());
        display_selects(p);
        for (auto st : p->appendnode(min, check_combination)) //ありそうな札を探索して追加
        {
            openlist.insert(st);
            std::string s = "";
            for (auto ss:st->get_select())
            {
                s += ss;
                //std::cout << s<<"\n";
            }
            check_combination[s] = 1;
        }
        if (openlist.size() > 2000)
        {
            int cc = 0;
            for (auto i = openlist.begin(); i != openlist.end();++cc)
            {
                if (cc > 500)
                    i = openlist.erase(i);
                else
                    ++i;

            }
            //openlist.erase(openlist.begin(), openlist.end());
        }
        openlist.erase(p);
        if (openlist.size() == 0)
            break;
        while ((*(openlist.begin()))->get_divide_num()==0)
        {
            p = *(openlist.begin());
            selectlist.insert(p);
            openlist.erase(p);
            if (openlist.size() == 0 || selectlist.size() == canditate_num)
                break;
        }
        if (selectlist.size() == canditate_num)
            break;
    }
    for (auto p : selectlist)
    {
        std::cout << "candidate:";
        display_selects(p);
        std::cout << "cost:" << p->get_cost() << "\n";
    }
    format_to_answer(*selectlist.begin());
}

int main(void)
{
    int d_num = DIVIDE_NUM;
    std::string procontoken = "procon-token:75c1fb88ffc5c55805bfe5f218d3e9ae47c97a9e5cb1527cb36bae8d9269df8e";
    std::string token = "token=75c1fb88ffc5c55805bfe5f218d3e9ae47c97a9e5cb1527cb36bae8d9269df8e";
    std::string URL = "https://procon33-practice.kosen.work/";
    std::string order = "curl ";
    std::string getinfo = order+URL +"match?" + token;
    std::string chunksfile = "chunks.txt";
    std::string getchunknum = "1";
    std::string postchunks = order +"-o "+chunksfile+" " + "-XPOST \"" + URL + "problem/chunks?n="+getchunknum+"&" + token + "\"";
    std::string probleminfofile="probleminfo.txt";
    std::string getprobleminfo = order +"-o "+probleminfofile+" "+ URL + "problem?" + token;
    std::ifstream file;
    std::string postanswer;
    std::string postanswerurl= URL + "problem?" + token;
    std::string answerfile = "answer.txt";
    std::string answer;
    std::string problemid= "\\\"qual-1-1\\\"";
    std::string fourierizefile="Fourierize.exe";
    int chunknum = 0;
    Sxs.resize(L_NUM);
    sorts.resize(L_NUM);
    for (int l = 0;l < L_NUM;++l)
    {
        for (int f = 0;f < F_NUM;++f)
        {
            fourier(l*F_NUM+f);
        }
    }
    while (true)
    {
        if (FROM_FILE)
        {
            std::cout << getinfo << "\n";
            std::system(getinfo.c_str());
            std::cout << getprobleminfo << "\n";
            std::system(getprobleminfo.c_str());
            file.open(probleminfofile);
            file >> problemid;
            if (problemid[0] != '{')
            {
                std::cout << "get failed\n";
                std::cin.get();
                file.close();
                continue;
            }
            d_num = std::stoi(problemid.substr(problemid.rfind(":") + 1, problemid.size() - problemid.rfind(":") - 1));
            std::string chunkmax;
            chunkmax = problemid;
            int pos = problemid.find(':');
            problemid = problemid.substr(pos + 1, problemid.find(',') - pos - 1);
            problemid.insert(0, "\\");
            problemid.insert(problemid.size() - 1, "\\");
            std::cout << problemid << "\n";
            std::cout << postchunks << "\n";
            std::system(postchunks.c_str());
            pos = 0;
            pos = chunkmax.find("\"", pos);
            int chunkmaxnum=0;
            while (pos != std::string::npos)
            {
                int posend = chunkmax.find("\"", pos + 1);
                if (chunkmaxnum == 2)
                {
                    chunkmaxnum=std::stoi( chunkmax.substr(posend + 2, 1));
                    break;
                }
                pos = chunkmax.find("\"", posend + 1);
                chunkmaxnum++;
            }
            std::cout << chunkmaxnum << "\n";
            std::vector<std::string> problemfile;
            file.close();
            file.open(chunksfile);
            std::string tmp;
            file >> tmp;
            std::cout << tmp << "\n\n\n";
            pos = 0;
            pos = tmp.find("\"", pos);
            while (pos != std::string::npos)
            {
                int posend = tmp.find("\"", pos + 1);
                problemfile.emplace_back(tmp.substr(pos + 1, posend - pos - 1));
                pos = tmp.find("\"", posend + 1);
            }
            chunknum = std::stoi(problemfile[1].substr(7,1));
            std::cout << chunknum << "\n";
            //for (auto dis : problemfile)
            //    std::cout << dis << "\n";
            std::string getproblem = order + "-o problem.wav " + URL + "problem/chunks/" + problemfile[1] + "?" + token;
            std::cout << getproblem << "\n";
            std::system(getproblem.c_str());
            std::system(fourierizefile.c_str());
        }
        bool is_back=false;
        while (true)
        {
            std::cout << "press 's' for starting or press 'b' for back\n";
            std::string startflag;
            std::cin >> startflag;
            if (startflag == "s")
            {
                break;
            }
            else if (startflag == "b")
                is_back = true;
        }
        if (is_back)
        {
            continue;
        }
        fourier(L_NUM * F_NUM);
        Astar(d_num);//chunknum,chunkmaxnumを用いて短縮
        if (FROM_FILE)
        {
            do {
                std::ifstream readfile;
                std::string line;
                readfile.open(answerfile);
                if (readfile.fail())
                {
                    continue;
                }
                while (std::getline(readfile, line))
                {
                    answer = line;
                }
                postanswer = order + "-X POST " + "\"" + postanswerurl + "\" " + "-H \"Content-Type:application/json\"" + " -d \"{\\\"problem_id\\\" : " + problemid + ",\\\"answers\\\" : " + answer + "}\" ";
                std::cout << postanswer << std::endl;
            } while (_getch() == 'r');
            std::system(postanswer.c_str());
        }
        std::cout << "press 'n' to continue\n";
        std::string is_continue;
        std::cin >> is_continue;
        if (is_continue != "n")
            break;
    }
	return 0;
}