#include "student_records.hpp"
#include <cassert>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>

namespace {
template<class Fn> void must_throw(Fn fn){bool threw=false;try{fn();}catch(const std::exception&){threw=true;}assert(threw);}
}
int main(){
    student::Records db;
    assert(!db.average() && db.all().empty());
    db.add(1,"Asha",87);db.add(2,"Ravi Kumar",93);
    assert(db.all().size()==2 && *db.average()==90.0);
    must_throw([&]{db.add(1,"Duplicate",42);});
    must_throw([&]{db.add(3,"Invalid",101);});
    must_throw([&]{db.add(3,"A|B",31);});
    must_throw([&]{db.add(0,"Zero",55);});
    assert(db.all().size()==2);
    assert(db.find(1) && db.find(1)->name=="Asha");
    assert(!db.find(9));
    assert(db.update(1,"Asha Singh",100));
    assert(!db.update(10,"Nobody",40));
    assert(db.erase(2));assert(!db.erase(2));
    assert(db.all().size()==1 && *db.average()==100.0);
    const auto nonce=std::chrono::steady_clock::now().time_since_epoch().count();
    const auto path=std::filesystem::temp_directory_path()/("ss-cpp-student-records-test-"+std::to_string(nonce)+".txt");
    assert(!std::filesystem::exists(path));
    db.save(path);
    student::Records imported;imported.load(path);
    assert(imported.all()==db.all());
    {
        std::ofstream out(path,std::ios::binary|std::ios::trunc);
        out<<"SS_CPP_STUDENTS_V1\n2|80|Valid\n2|77|Duplicate\n";
    }
    must_throw([&]{imported.load(path);});
    assert(imported.all()==db.all());
    {
        std::ofstream out(path,std::ios::binary|std::ios::trunc);
        out<<"SS_CPP_STUDENTS_V1\n3|300|Out of range\n";
    }
    must_throw([&]{imported.load(path);});
    assert(imported.all()==db.all());
    std::filesystem::remove(path);
    std::cout<<"PASS: C++ capstone validation, CRUD, roundtrip, transactionality, tests\n";
}
