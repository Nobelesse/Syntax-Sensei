#pragma once
#include <cstddef>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

namespace student {
struct Record { int id; std::string name; int grade; bool operator==(const Record&) const = default; };
class Records {
public:
    void add(int id, std::string name, int grade);
    bool update(int id, std::string name, int grade);
    bool erase(int id);
    std::optional<Record> find(int id) const;
    const std::vector<Record>& all() const noexcept { return items_; }
    std::optional<double> average() const;
    void save(const std::filesystem::path& path) const;
    void load(const std::filesystem::path& path);
private:
    std::vector<Record> items_;
    static void validate(int id,const std::string& name,int grade);
};
}
