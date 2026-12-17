#include "student_records.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

static int valid_name(const char *name) {
    if (name == NULL) return 0;
    size_t len = strlen(name);
    if (len == 0U || len >= SS_MAX_NAME) return 0;
    for (size_t i = 0; i < len; ++i) {
        char ch = name[i];
        if (ch == '|' || ch == '\n' || ch == '\r' || (unsigned char)ch < 32U) return 0;
    }
    return 1;
}

const Student *records_find(const Records *records, unsigned id) {
    if (records == NULL || id == 0U) return NULL;
    for (size_t i = 0; i < records->count; ++i) {
        if (records->items[i].id == id) return &records->items[i];
    }
    return NULL;
}

int records_add(Records *records, unsigned id, const char *name, int grade) {
    if (records == NULL || records->count >= SS_MAX_STUDENTS || id == 0U ||
        grade < 0 || grade > 100 || !valid_name(name) || records_find(records, id) != NULL) return 0;
    Student *entry = &records->items[records->count];
    entry->id = id;
    memcpy(entry->name, name, strlen(name) + 1U);
    entry->grade = grade;
    records->count += 1U;
    return 1;
}

double records_average(const Records *records) {
    if (records == NULL || records->count == 0U) return 0.0;
    long total = 0;
    for (size_t i = 0; i < records->count; ++i) total += records->items[i].grade;
    return (double)total / (double)records->count;
}

int records_save(const Records *records, const char *path) {
    if (records == NULL || path == NULL) return 0;
    FILE *file = fopen(path, "w");
    if (file == NULL) return 0;
    int ok = fprintf(file, "SS-C-RECORDS|1\n") >= 0;
    for (size_t i = 0; ok && i < records->count; ++i) {
        const Student *s = &records->items[i];
        if (fprintf(file, "%u|%s|%d\n", s->id, s->name, s->grade) < 0) ok = 0;
    }
    if (fclose(file) != 0) ok = 0;
    return ok;
}

int records_load(Records *records, const char *path) {
    if (records == NULL || path == NULL) return 0;
    FILE *file = fopen(path, "r");
    if (file == NULL) return 0;
    Records *candidate = calloc(1U, sizeof *candidate);
    if (candidate == NULL) { fclose(file); return 0; }
    char line[256];
    int ok = fgets(line, sizeof line, file) != NULL && strcmp(line, "SS-C-RECORDS|1\n") == 0;
    while (ok && fgets(line, sizeof line, file) != NULL) {
        if (strchr(line, '\n') == NULL) { ok = 0; break; }
        unsigned id = 0U;
        int grade = 0;
        char name[SS_MAX_NAME];
        int consumed = 0;
        /* %n verifies that the entire line was parsed; reject malformed tails. */
        if (sscanf(line, "%u|%47[^|]|%d%n", &id, name, &grade, &consumed) != 3 ||
            consumed <= 0 || strcmp(line + consumed, "\n") != 0 ||
            !records_add(candidate, id, name, grade)) ok = 0;
    }
    if (ferror(file)) ok = 0;
    if (fclose(file) != 0) ok = 0;
    if (ok) *records = *candidate; /* Commit only after complete validation. */
    free(candidate);
    return ok;
}

#ifndef STUDENT_RECORDS_TEST
static void list_records(const Records *records) {
    for (size_t i = 0; i < records->count; ++i) {
        const Student *s = &records->items[i];
        printf("%u | %s | %d\n", s->id, s->name, s->grade);
    }
    printf("Total: %zu, average: %.2f\n", records->count, records_average(records));
}

int main(void) {
    Records records = {0};
    char input[256];
    puts("Syntax-Sensei C Student Records Manager");
    for (;;) {
        puts("1 Add | 2 List | 3 Find | 4 Save | 5 Load | 0 Exit");
        if (fgets(input, sizeof input, stdin) == NULL) return 0;
        int cmd = -1;
        if (sscanf(input, "%d", &cmd) != 1) { puts("Invalid selection."); continue; }
        if (cmd == 0) break;
        if (cmd == 1) {
            unsigned id = 0U; int grade = -1; char name[SS_MAX_NAME];
            puts("Enter: ID name grade (single-word name)");
            if (fgets(input, sizeof input, stdin) == NULL) return 0;
            if (sscanf(input, "%u %47s %d", &id, name, &grade) != 3 ||
                !records_add(&records, id, name, grade)) puts("Rejected: check ID, name, grade, or capacity.");
            else puts("Added.");
        } else if (cmd == 2) {
            list_records(&records);
        } else if (cmd == 3) {
            unsigned id=0U; puts("Enter ID:");
            if (fgets(input, sizeof input, stdin) == NULL) return 0;
            if (sscanf(input, "%u", &id) != 1) { puts("Invalid ID."); continue; }
            const Student *s = records_find(&records,id);
            if (s == NULL) puts("Not found."); else printf("%u | %s | %d\n",s->id,s->name,s->grade);
        } else if (cmd == 4 || cmd == 5) {
            puts("Enter filename:");
            if (fgets(input, sizeof input, stdin) == NULL) return 0;
            input[strcspn(input,"\r\n")]='\0';
            if (input[0] == '\0') { puts("Invalid filename."); continue; }
            int ok = cmd == 4 ? records_save(&records,input) : records_load(&records,input);
            puts(ok ? "Success." : "File operation failed (existing memory records preserved after failed load).");
        } else puts("Invalid selection.");
    }
    return 0;
}
#endif
