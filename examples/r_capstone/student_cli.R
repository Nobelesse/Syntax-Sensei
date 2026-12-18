# Optional CLI; nothing executes when this file is sourced.
source('student_records.R')
run_student_cli <- function() {
  store <- new_student_store()
  repeat {
    choice <- readline('1 Add | 2 List | 3 Report | 0 Quit > ')
    if (choice == '0') break
    if (choice == '1') {
      # Real applications should use explicit input validation, not eval(parse(...)).
      id <- suppressWarnings(as.integer(readline('ID: ')))
      name <- readline('Name: ')
      grade <- suppressWarnings(as.numeric(readline('Grade: ')))
      group <- readline('Group: ')
      tryCatch({ store <- add_student(store, id, name, grade, group); cat('Saved\n') },
               error = function(e) cat('Error:', conditionMessage(e), '\n'))
    } else if (choice == '2') print(store)
    else if (choice == '3') print(report_students(store))
    else cat('Unknown menu selection\n')
  }
  invisible(store)
}
if (sys.nframe() == 0L) run_student_cli()
