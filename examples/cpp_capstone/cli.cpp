#include "student_records.hpp"
#include <iostream>
#include <iomanip>
#include <stdexcept>
#include <limits>
#include <string>

int main(){
    student::Records db;
    std::cout<<"Syntax-Sensei C++ Student Records\n";
    for(std::string cmd; std::cout<<"Command [add/list/average/save/load/quit]: " && std::cin>>cmd;){
        try{
            if(cmd=="quit") break;
            if(cmd=="add"){
                int id=0,grade=0;std::string name;
                if(!(std::cin>>id>>grade>>std::quoted(name)))throw std::runtime_error("expected ID, grade, quoted name");
                db.add(id,name,grade);std::cout<<"Added\n";
            }else if(cmd=="list"){
                for(const auto& r:db.all())std::cout<<r.id<<' '<<r.name<<' '<<r.grade<<'\n';
            }else if(cmd=="average"){
                const auto average=db.average();
                if(average)std::cout<<*average<<'\n';else std::cout<<"No records\n";
            }else if(cmd=="save"){
                db.save("students.txt");std::cout<<"Saved\n";
            }else if(cmd=="load"){
                db.load("students.txt");std::cout<<"Loaded\n";
            }else std::cout<<"Unknown command\n";
        }catch(const std::exception& e){std::cout<<"Error: "<<e.what()<<'\n';
            if(!std::cin){std::cin.clear();std::cin.ignore(std::numeric_limits<std::streamsize>::max(),'\n');}}
    }
}
