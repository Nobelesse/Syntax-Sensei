#ifndef SS_STUDENT_RECORDS_H
#define SS_STUDENT_RECORDS_H
#include <stddef.h>

#define SS_MAX_STUDENTS 100U
#define SS_MAX_NAME 48U

typedef struct {
    unsigned id;
    char name[SS_MAX_NAME];
    int grade;
} Student;

typedef struct {
    Student items[SS_MAX_STUDENTS];
    size_t count;
} Records;

int records_add(Records *records, unsigned id, const char *name, int grade);
const Student *records_find(const Records *records, unsigned id);
double records_average(const Records *records);
int records_save(const Records *records, const char *path);
int records_load(Records *records, const char *path);
#endif
