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

#define CANDIDATE_NUM 3
#define DIVIDE_NUM 3
#define L_NUM 2
#define F_NUM 44
std::vector<std::vector<float>> pSx;
std::vector<std::vector<int>> psorts;
std::vector<std::vector<std::vector<std::vector<float>>>> Sxs;
std::vector<std::vector<std::vector<std::vector<std::vector<int>>>>> sorts;
float min = 1.8f;      //‚±‚±‚Ì’²®Ÿ‘æ‚Å‚Ç‚¤‚È‚é‚©

struct CompareString
{
    bool operator()(std::string const& ln, std::string const& rn) const
    {
        if (ln < rn)
            return true;
        else if (ln > rn)
            return false;
        //ˆê’v‚µ‚½‚Æ‚«
        return false;
    }
};

class Node
{
private:
    std::vector<std::vector<float>> _state;
    std::vector<std::vector<int>> _psorts;
    float _cost=0;
    int _tag = 1;
    int _divide_num;
    std::set<std::string, CompareString> _select;
public:
    Node(std::vector<std::vector<float>> state, std::vector<std::vector<int>> psorts, int divide_num, std::set<std::string, CompareString> select) : _state(state),_psorts(psorts),_divide_num(divide_num),_select(select)
    {

    }

    Node(std::vector<std::vector<float>> state, std::vector<std::vector<int>> psorts, int divide_num, std::set<std::string, CompareString> select,int tag,float cost) : _state(state), _psorts(psorts), _divide_num(divide_num), _select(select), _tag(tag), _cost(cost)
    {

    }

    std::vector<std::shared_ptr<Node>> calc_node_info(int l,int f,float min, std::unordered_map<std::string, int> check_combo)  //Ÿ‚Ìƒm[ƒh‚ğŒvZ‚·‚é
    {
        std::vector<std::shared_ptr<Node>> next;
        std::stringstream fz;
        fz << std::setfill('0')<<std::setw(2)<<f;
        std::cout << l << fz.str() << ":start\n";
        for (int j = 0;j < Sxs[l][f].size();++j)
        {
            //std::cout << j<<"\n";
            if (sorts[l][f][0].size() + 1 <= j - _tag + _psorts.size()-(_psorts.size()/8))
            {
                std::cout << Sxs[l][f].size() << ":" << pSx.size() << "\n";
                std::cout <<j<< ":break\n";
                break;
            }
            std::string tmps = "";
            std::set<std::string, CompareString> tmpselect=_select;
            tmpselect.insert(std::to_string(l) + fz.str() + ":" + std::to_string(j));
            for (auto s : tmpselect)
            {
                tmps += s;
            }
            if (check_combo.count(tmps) != 0)
                continue;
            bool flag = true;
            int sumdif = 0;
            for (int tag = 0;tag < _state.size();++tag)
            {
                if (j - _tag + tag < 0)
                {
                    flag = false;
                    break;
                }
                else if (sorts[l][f][0].size() <= j - _tag + tag || _psorts.size() <= tag)
                {
                    //flag = false;
                    break;
                }
                int mount_num = _psorts[tag].size();
                int dif = 0;
                for (int k = 0;k < sorts[l][f][0][j - _tag + tag].size();++k)
                {
                    int right = mount_num - 1;
                    int left = 0;
                    int aim = sorts[l][f][0][j - _tag + tag][k];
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
                        dif = dif + (std::abs(_psorts[tag][mount_num - 1] - aim));
                    else 
                    {
                        if (std::abs(_psorts[tag][right] - aim) >= std::abs(_psorts[tag][left] - aim))
                            dif = dif + (std::abs(_psorts[tag][left] - aim));
                        else
                            dif = dif + (std::abs(_psorts[tag][right] - aim));
                    }
                    sumdif += dif;
                    if (dif > min * sorts[l][f][0][j - _tag + tag].size())
                    {
                        flag = false;
                        break;
                    }
                    dif = 0;    //‚±‚±‚ç•Ó‚Í‚¢‚¶‚ê‚é‚©‚à
                }
                if (flag == false)
                    break;

            }
            if (flag == true)
            {
                auto state = calc_state(l, f, j, Sxs);
                std::cout << "(" << l <<","<< f <<","<<j << ")\n";
                std::shared_ptr<Node> tmp(new Node(state, _psorts, _divide_num - 1, tmpselect, _tag, calc_evaluation(state)+sumdif*0.5));
                next.push_back(tmp);
            }
        }
        std::cout << l << fz.str() << ":end\n";
        return next;
    }
    
    inline std::vector<std::vector<float>> calc_state(int l,int f,int j, std::vector<std::vector<std::vector<std::vector<float>>>> Sxs)
    {
        auto state = _state;
        for (int tag = 0;tag < state.size();++tag)
        {
            if (j - _tag + tag < 0)
                continue;
            else if (j - _tag + tag >= Sxs[l][f].size())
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

    inline float calc_evaluation(std::vector<std::vector<float>> state)
    {
        float tm = 0;
        int mcount = 0;
        for (int tag = 0; tag < state.size();++tag)
        {
            for (int x = 0;x < state[tag].size();++x)
            {
                tm += std::abs(state[tag][x]);
                if (state[tag][x] < 0)
                {
                    //std::cout << "kasan\n";
                    mcount += 5;
                }
            }
        }
        tm += mcount;
        return tm;          
    }

    std::vector<std::shared_ptr<Node>> appendnode(float min, std::unordered_map<std::string, int> check_combo)
    {
        std::vector<std::shared_ptr<Node>> next_node;
        for (int l = 0;l < L_NUM;++l)
        {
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
                for (auto s : calc_node_info(l, f, min, check_combo))
                {
                    //std::cout << s->get_cost() << "\n";
                    next_node.push_back(s);
                }
                //std::cout << "original:" << next_node.size() << "\n";
            }
        }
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
//openlist‚Æclosedlist‚Å—p‚¢‚éstd::set‚Ì”äŠr—p\‘¢‘Ì
struct CompareNode
{
    bool operator()(std::shared_ptr<Node> const& ln, std::shared_ptr<Node> const& rn) const
    {
        if (ln->get_cost() < rn->get_cost())
            return true;
        else if (ln->get_cost() > rn->get_cost())
            return false;
        //ˆê’v‚µ‚½‚Æ‚«
        return false;
    }
};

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
    std::string preface= "..\\pythonAstar\\Spectrograms\\" + lang;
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

inline std::vector<std::vector<int>> grad_nsort(std::vector<std::vector<float>> check,int num,int count)//set‚ğg‚¤‚Æ‘‚¢‚©‚à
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
    for (int i = 0;i < grad.size();++i)
    {
        for (int j = 0;j < grad[i].size()-1;++j)
        {
            if (grad[i][j] >= 0 && grad[i][j + 1] < 0)
            {
                gradn[i].emplace_back(j+1);
            }
        }
    }
    //std::cout << "grad1";
    if (count == (L_NUM * F_NUM))
    {

        return gradn;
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
                //std::cout << gradn[i][j] << "\n";
                if (check[i][j] > check[i][max])
                {
                    max = j;
                    maxnn = nn;
                }
                ++nn;
            }
            gradnsort[i].emplace_back(max);
            //std::cout << gradn[i][max] << "\n";
            //getchar();
            gradn[i].erase(gradn[i].begin() + maxnn);
        }
    }
    //std::cout << "grad2";
    return gradnsort;
}

void fourier(int count)  
{
    std::vector<std::vector<float>> Sx(read_spectrogram(count));
    std::vector<std::vector<int>> grad(grad_nsort(Sx, 10,count));
    //std::cout << grad[0].size() << "\n";
    if (count / F_NUM >= L_NUM)
    {
        pSx=Sx;
        psorts=grad;
    }
    else
    {
        Sxs[count / F_NUM].emplace_back(Sx);
        sorts[count / F_NUM][count % F_NUM].emplace_back(grad); //([count%F_NUM]‚ğÁ‚µ‚½‚ç—]Œv‚È0‚ªÁ‚¦‚é)‹C‚ªŒü‚¢‚½‚ç•ÏX
    }
    std::cout << count << "\n";
}

void display_selects(std::shared_ptr<Node> best)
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

void format_to_answer(std::shared_ptr<Node> best)//–â‘èid‚²‚Æ‚É“š‚¦‚Ìƒtƒ@ƒCƒ‹‚ğ•ª‚¯‚½‚¢
{
    std::string answer = "[";
    int select_max = best->get_select().size();
    int count = 0;
    for (auto s : best->get_select())
    {
        count++;
        std::stringstream fz;
        fz << std::setfill('0') << std::setw(2) << std::stoi(s.substr(1, 2)) + 1;
        answer=answer+"\""+fz.str()+"\"";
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

void some_appends(std::set<std::shared_ptr<Node>, CompareNode> op, std::set<std::shared_ptr<Node>, CompareNode> selectlist, std::unordered_map<std::string, int> check_combination)
{
    auto openlist = op;
    int repeat_max = 15;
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
            std::shared_ptr<Node> tmp(new Node(state, psorts, stp->get_divide_num() - 1, tmpselect, 1, stp->calc_evaluation(state)));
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
        /*if (repeat_num < repeat_max)
            continue;*/
        openlist.clear();//‚à‚Á‚½‚¢‚È‚¢‚©‚à
        for (auto st : stp->appendnode(min, check_combination)) //‚ ‚è‚»‚¤‚ÈD‚ğ’Tõ‚µ‚Ä’Ç‰Á
        {
            openlist.insert(st);
        }
    }
    format_to_answer(*(selectlist.begin()));
    
}

void Astar()
{
	int canditate_num = CANDIDATE_NUM;
    int divide_num = DIVIDE_NUM;
    std::cout << "c++:A*" << std::endl;
    std::set<std::string, CompareString> ini;
    std::unordered_map<std::string, int> check_combination;    //‘g‚İ‡‚í‚¹Šm”F—pƒŠƒXƒg
    std::shared_ptr<Node> node(new Node(pSx, psorts, divide_num, ini));   //‰Šúƒm[ƒh‚Ì¶¬
    std::set<std::shared_ptr<Node>, CompareNode> openlist;
    std::set<std::shared_ptr<Node>, CompareNode> selectlist;
    for (auto st : node->appendnode(min, check_combination)) //‚ ‚è‚»‚¤‚ÈD‚ğ’Tõ‚µ‚Ä’Ç‰Á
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
    std::cin.get();
    //return;
    std::cout << openlist.size() << "\n";
    while (openlist.size() > 0)
    {
        //std::cout << "a\n";
        std::shared_ptr<Node> p = *(openlist.begin());
        display_selects(p);
        for (auto st : p->appendnode(min, check_combination)) //‚ ‚è‚»‚¤‚ÈD‚ğ’Tõ‚µ‚Ä’Ç‰Á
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
        if (openlist.size() > 3000)
        {
            int cc = 0;
            for (auto i = openlist.begin(); i != openlist.end();cc++)
            {
                if (cc > 1000)
                    i = openlist.erase(i);
                else
                    ++i;

            }
            openlist.erase(openlist.begin(), openlist.end());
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
    }
}

int main(void)
{
    //std::string dir = "C:\\Users\\Šâ­\\source\\repos\\";
    //std::string dir2 = "..\\..\\";
    std::string problem = "problem.ppm";
    std::string procontoken = "procon-token:75c1fb88ffc5c55805bfe5f218d3e9ae47c97a9e5cb1527cb36bae8d9269df8e";
    std::string token = "token=75c1fb88ffc5c55805bfe5f218d3e9ae47c97a9e5cb1527cb36bae8d9269df8e";
    std::string URL = "https://procon33-practice.kosen.work/";
    std::string answerfile = "answer.txt";
    std::string answer;
    std::string order = "curl ";
    std::string getinfo = order+URL +"match?" + token;
    std::string postchunks = order + URL + "/problem/chunks?n=1?" + token;//?
    std::string getprobleminfo = order + URL + "problem?" + token;
    std::string getproblem = order + URL + "problem/chunks/:filename?" + token;
    std::string problemid= "\"qual-1-1\"";
    std::string postanswer;
    std::cout << getinfo << "\n";
    std::system(getinfo.c_str());
    std::system(getprobleminfo.c_str());
    std::system(postchunks.c_str());
    std::system(getproblem.c_str());
    //exit(0);
    /*do{
        order += "-L -H "+token+ "-o "+ dir + problem + URL +"/"+ problem;
        std::system(order.c_str());
    } while (_getch() == 'r');*/
    //Sxs.resize(L_NUM);
    //sorts.resize(L_NUM);
    //for (int l = 0;l < L_NUM;++l)
    //{
    //    //Sxs[l].resize(F_NUM);
    //    sorts[l].resize(F_NUM);
    //    for (int f = 0;f < F_NUM;++f)
    //    {
    //        fourier(l*F_NUM+f);
    //        //getchar();
    //    }
    //}
    while (true)
    {
        //fourier(L_NUM * F_NUM);
        //Astar();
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
            postanswer=order+"-X POST -H \"Content-Type: application/json\" -H "+procontoken+" -d \"{\"problem_id\" : " + problemid + ",\"answers\" : " + answer + "}\" " + URL;
            std::cout << postanswer << std::endl;
        } while (_getch() == 'r');
        std::system(postanswer.c_str());
        std::cout << "press 'n' to continue\n";
        std::string is_continue;
        std::cin >> is_continue;
        if (is_continue != "n")
            break;
    }
	return 0;
}