#include <vector>
#include <queue>
#include <string>
#include<sstream>
#include <unordered_map>
#include <cmath>
#include <cstdio>
#include <set>
#include <iomanip>
#include<array>
#include<iostream>
#include<iomanip>
#include<fstream>
#include<chrono>

#define CANDIDATE_NUM 3
#define DIVIDE_NUM 3
#define L_NUM 2
#define F_NUM 44
std::vector<std::vector<float>> pSx;
std::vector<std::vector<int>> psorts;
std::vector<std::vector<std::vector<std::vector<float>>>> Sxs;
std::vector<std::vector<std::vector<std::vector<std::vector<int>>>>> sorts;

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

    //std::vector<std::string> sort_select(std::string check)//kokokamo
    //{
    //    auto check_list = _select;
    //    for (size_t snum = 1;snum < _select.size();snum++)
    //    {
    //        if (check < _select[snum])
    //        {
    //            check_list.insert(_select.begin()+snum,check);
    //            return check_list;
    //        }
    //    }
    //    check_list.push_back(check);
    //    return check_list;
    //}

    std::vector<std::shared_ptr<Node>> calc_node_info(size_t l,size_t f,float min, std::unordered_map<std::string, int> check_combo)
    {
        std::vector<std::shared_ptr<Node>> next;
        std::stringstream fz;
        fz << std::setfill('0')<<std::setw(2)<<f;
        std::cout << l << f << ":start\n";
        for (int j = 0;j < Sxs[l][f].size();j++)
        {
            //std::cout << j<<"\n";
            if (sorts[l][f][0].size() + 1 <= j - _tag + _psorts.size())
                break;
            std::string tmps = "";
            std::set<std::string, CompareString> tmpselect=_select;
            tmpselect.insert(std::to_string(l) + fz.str() + ":" + std::to_string(j));
            for (auto s : tmpselect)
            {
                tmps += s;
            }
            //for (auto s : sort_select(std::to_string(l) + fz.str() + ":" + std::to_string(j)))
            //{
            //    /*if (s.compare("-1"))
            //        continue;*/
            //    tmps += s;
            //}
            if (check_combo.count(tmps) != 0)
                continue;
            bool flag = true;
            //std::cout << "a\n";
            for (int tag = 0;tag < _state.size();tag++)
            {
                if (j - _tag + tag < 0)
                {
                    flag = false;
                    break;
                }
                else if (sorts[l][f][0].size() <= j - _tag + tag || _psorts.size() <= tag)
                {
                    flag = false;
                    break;
                }
                int mount_num = _psorts[tag].size();
                int dif = 0;
                for (int k = 0;k < sorts[l][f][0][j - _tag + tag].size();k++)
                {
                    int right = mount_num - 1;
                    int left = 0;
                    int aim = sorts[l][f][0][j - _tag + tag][k];
                    while (left <= right)
                    {
                        /*std::cout << "----------------------------------------\n";
                        std::cout << "lower:"<<left<<"\n";
                        std::cout << "upper:"<<right<<"\n";
                        std::cout << "aim:"<<aim<<"\n";*/
                        int middle = (left + right) / 2;
                        /*std::cout << "middlenum:"<<_psorts[tag][middle] << "\n";
                        std::cout << "----------------------------------------\n";*/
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
                        dif = 0;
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
                    //std::cout << dif << "\n";
                    if (dif > min * sorts[l][f][0][j - _tag + tag].size())
                    {
                        flag = false;
                        break;
                    }
                    //dif = 0;
                }
                if (flag == false)
                    break;

            }
            if (flag == true)
            {
                auto state = calc_state(l, f, j, Sxs);
                std::cout << "(" << l <<","<< f <<","<<j << ")\n";
                //std::shared_ptr<Node> tmp(new Node(state, _psorts, _divide_num - 1, sort_select(std::to_string(l) + fz.str() + ":" + std::to_string(j)), _tag, calc_evaluation(state)));
                std::shared_ptr<Node> tmp(new Node(state, _psorts, _divide_num - 1, tmpselect, _tag, calc_evaluation(state)));
                next.push_back(tmp);
                //std::cout << next.size() << "\n";
            }
        }
        std::cout << l << f << ":end\n";
        return next;
    }
    
    std::vector<std::vector<float>> calc_state(size_t l,size_t f,int j, std::vector<std::vector<std::vector<std::vector<float>>>> Sxs)
    {
        auto state = _state;
        for (int tag = 0;tag < _state.size();tag++)
        {
            if (j - _tag + tag < 0)
                continue;
            else if (j - _tag + tag >= Sxs[l][f].size())
            {
                break;
            }
            for (int x = 0;x < _state[tag].size();x++)
            {
                if (x >= Sxs[l][f][j - _tag + tag].size())
                    break;
                float sub = _state[tag][x]-Sxs[l][f][j - _tag + tag][x];
                state[tag][x] = sub;
            }
        }
        return state;
    }

    float calc_evaluation(std::vector<std::vector<float>> state)
    {
        float tm = 0;
        size_t mcount = 0;
        for (size_t tag = 0; tag < state.size();tag++)
        {
            for (size_t x = 0;x < state[tag].size();x++)
            {
                tm += std::abs(state[tag][x]);
                if (state[tag][x] < 0)
                    mcount += 2;
            }
        }
        tm += mcount;
        return tm;          
    }

    std::vector<std::shared_ptr<Node>> appendnode(float min, std::unordered_map<std::string, int> check_combo)
    {
        std::vector<std::shared_ptr<Node>> next_node;
        for (size_t l = 0;l < L_NUM;l++)
        {
            for (size_t f = 0;f < F_NUM;f++)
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
//openlistとclosedlistで用いるstd::setの比較用構造体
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

std::vector<std::vector<float>> read_spectrogram(size_t count)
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
    size_t k = 0;
    std::vector<std::vector<float>> Sx;
    while (true)
    {
        std::ifstream readfile;
        std::string line;
        readfile.open("..\\pythonAstar\\Spectrograms\\" + lang + std::to_string(count) + "_" + std::to_string(k) + ".txt");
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
        k++;
        readfile.close();
    }
    return Sx;
}

std::vector<std::vector<int>> grad_nsort(std::vector<std::vector<float>> check,size_t num,size_t count)
{
    //std::cout << "grad";
    std::vector<std::vector<float>> grad(check.size());
    for (size_t i = 0;i < check.size();i++)
    {
        for (size_t j = 0;j < check[i].size()-1;j++)
        {
            grad[i].emplace_back(check[i][j + 1] - check[i][j]);
        }
    }
    std::vector<std::vector<int>> gradn(check.size());
    for (size_t i = 0;i < grad.size();i++)
    {
        for (size_t j = 0;j < grad[i].size()-1;j++)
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
    for (size_t i = 0;i < gradn.size();i++)
    {
        if (num < 0)
        {
            num = gradn[i].size();
        }
        for (size_t t = 0;t < num;t++)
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
                nn++;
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

void fourier(size_t count)  
{
    std::vector<std::vector<float>> Sx(read_spectrogram(count));
    std::vector<std::vector<int>> grad(grad_nsort(Sx, 9,count));
    //std::cout << grad[0].size() << "\n";
    if (count / F_NUM >= L_NUM)
    {
        pSx=Sx;
        psorts=grad;
    }
    else
    {
        Sxs[count / F_NUM].emplace_back(Sx);
        sorts[count / F_NUM][count % F_NUM].emplace_back(grad); //([count%F_NUM]を消したら余計な0が消える)気が向いたら変更
    }
    std::cout << count << "\n";
}

void display_selects(std::shared_ptr<Node> best)
{
    for (auto s : best->get_select())
    {
        std::cout << "\"" <<s<< "\""<<" ";
    }
    std::cout << "\n";
}

void Astar()
{
	int canditate_num = CANDIDATE_NUM;
    int divide_num = DIVIDE_NUM;
    float min = 1.8f;      //ここの調整次第でどうなるか
    std::cout << "c++:A*" << std::endl;
    std::set<std::string, CompareString> ini;
    std::unordered_map<std::string, int> check_combination;    //組み合わせ確認用リスト
    std::shared_ptr<Node> node(new Node(pSx, psorts, divide_num, ini));   //初期ノードの生成
    std::set<std::shared_ptr<Node>, CompareNode> openlist;
    std::set<std::shared_ptr<Node>, CompareNode> selectlist;
    for (auto st : node->appendnode(min, check_combination)) //ありそうな札を探索して追加
    {
        openlist.insert(st);
        
        /*std::string s = "";
        for (size_t i = 1;i < st->get_select().size();i++)
        {
            s += st->get_select()[i];
        }
        check_combination[s] = 1;*/
    }
    //std::cout << "end.open";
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
    Sxs.resize(L_NUM);
    sorts.resize(L_NUM);
    for (size_t l = 0;l < L_NUM;l++)
    {
        //Sxs[l].resize(F_NUM);
        sorts[l].resize(F_NUM);
        for (size_t f = 0;f < F_NUM;f++)
        {
            fourier(l*F_NUM+f);
            //getchar();
        }
    }
    fourier(L_NUM * F_NUM);
	Astar();
	return 0;
}