#include "student_records.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int main(void) {
    Records records = {0};
    assert(records_average(&records) == 0.0);
    assert(records_add(&records, 7U, "Asha", 91));
    assert(records_add(&records, 8U, "Dev", 71));
    assert(records.count == 2U && records_average(&records) == 81.0);
    assert(!records_add(&records, 7U, "Other", 85));
    assert(!records_add(&records, 0U, "Other", 85));
    assert(!records_add(&records, 9U, "Other", -1));
    assert(!records_add(&records, 9U, "Other", 101));
    assert(!records_add(&records, 9U, "Invalid|Name", 85));
    assert(records_find(&records, 7U) != NULL);
    assert(strcmp(records_find(&records,7U)->name, "Asha") == 0);
    assert(records_find(&records, 123U) == NULL);
    const char *path = "ss_capstone_fixture.txt";
    assert(records_save(&records, path));
    Records loaded = {0};
    assert(records_load(&loaded, path));
    assert(loaded.count == 2U && loaded.items[1].grade == 71);
    assert(remove(path) == 0);
    /* Invalid file must never overwrite live memory state. */
    FILE *invalid = fopen(path,"w");
    assert(invalid != NULL);
    assert(fputs("SS-C-RECORDS|1\n5|Too|150\n",invalid) != EOF);
    assert(fclose(invalid) == 0);
    assert(!records_load(&loaded,path));
    assert(loaded.count == 2U && loaded.items[0].id == 7U);
    assert(remove(path) == 0);
    puts("PASS: C capstone add/validate/find/average/save/load/atomic-reject tests");
    return 0;
}
