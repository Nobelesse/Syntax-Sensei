#include "student_records.hpp"
#include <algorithm>
#include <fstream>
#include <iomanip>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <utility>

namespace student {
void Records::validate(int id, const std::string& name, int grade) {
    if(id<=0 || grade<0 || grade>100 || name.empty() || name.size()>60)
        throw std::invalid_argument("invalid student ID, grade or name length");
    for (const unsigned char ch : name) {
        if(ch<' ' || ch>126 || ch=='|' || ch=='\\')
            throw std::invalid_argument("name contains an unsupported character");
    }
}
void Records::add(int id,std::string name,int grade) {
    validate(id,name,grade);
    if(find(id)) throw std::invalid_argument("duplicate student ID");
    items_.push_back({id,std::move(name),grade});
}
bool Records::update(int id,std::string name,int grade) {
    validate(id,name,grade);
    for(auto& item:items_) if(item.id==id) { item.name=std::move(name);item.grade=grade;return true; }
    return false;
}
bool Records::erase(int id) {
    const auto before=items_.size();
    std::erase_if(items_,[id](const Record& r){return r.id==id;});
    return items_.size()!=before;
}
std::optional<Record> Records::find(int id) const {
    const auto it=std::find_if(items_.begin(),items_.end(),[id](const Record& r){return r.id==id;});
    if(it==items_.end()) return std::nullopt;
    return *it;
}
std::optional<double> Records::average() const {
    if(items_.empty()) return std::nullopt;
    const double sum=std::accumulate(items_.begin(),items_.end(),0.0,
       [](double acc,const Record& r){return acc+static_cast<double>(r.grade);});
    return sum/static_cast<double>(items_.size());
}
void Records::save(const std::filesystem::path& path) const {
    std::ofstream out(path,std::ios::binary|std::ios::trunc);
    if(!out) throw std::runtime_error("cannot open output file");
    out<<"SS_CPP_STUDENTS_V1\n";
    for(const auto& r:items_) out<<r.id<<'|'<<r.grade<<'|'<<r.name<<'\n';
    out.flush();
    if(!out) throw std::runtime_error("cannot finish writing records");
}
void Records::load(const std::filesystem::path& path) {
    std::ifstream in(path,std::ios::binary);
    if(!in) throw std::runtime_error("cannot open input file");
    std::string line;
    if(!std::getline(in,line) || line!="SS_CPP_STUDENTS_V1")
        throw std::runtime_error("unsupported records file version");
    Records candidate;
    while(std::getline(in,line)) {
        if(line.empty()||line.back()=='\r') throw std::runtime_error("malformed record");
        const auto p1=line.find('|');
        const auto p2=(p1==std::string::npos)?std::string::npos:line.find('|',p1+1);
        if(p1==std::string::npos||p2==std::string::npos||line.find('|',p2+1)!=std::string::npos)
            throw std::runtime_error("malformed delimiters");
        const std::string idtext=line.substr(0,p1), gradetext=line.substr(p1+1,p2-p1-1);
        const std::string name=line.substr(p2+1);
        // Decimal serialization is canonical: no signs, spaces or leading zeroes.
        auto number=[](const std::string& text)->int {
            if(text.empty() || (text.size()>1 && text.front()=='0'))throw std::runtime_error("invalid numeric field");
            int n=0;
            for(char c:text){if(c<'0'||c>'9')throw std::runtime_error("non-digit field");
               if(n>(std::numeric_limits<int>::max()-(c-'0'))/10)throw std::runtime_error("numeric field overflow");
               n=n*10+(c-'0');}
            return n;
        };
        candidate.add(number(idtext),name,number(gradetext));
    }
    if(in.bad()) throw std::runtime_error("input read error");
    items_.swap(candidate.items_); // Commit only after complete validation.
}
}
