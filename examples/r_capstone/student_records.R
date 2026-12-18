# Offline reference implementation, base R only.
# Sourcing this file defines functions but never reads/writes learner data.

new_student_store <- function() {
  data.frame(id = integer(0), name = character(0), grade = numeric(0),
             group = character(0), stringsAsFactors = FALSE)
}

validate_student <- function(id, name, grade, group) {
  if (!is.numeric(id) || length(id) != 1L || is.na(id) || !is.finite(id) ||
      id <= 0 || id != floor(id) || id > .Machine$integer.max)
    stop('id must be a positive integer')
  if (!is.character(name) || length(name) != 1L || is.na(name) ||
      nchar(trimws(name), type = 'chars') == 0L || nchar(name, type = 'chars') > 80L)
    stop('name must contain 1 to 80 characters')
  if (!is.numeric(grade) || length(grade) != 1L || is.na(grade) ||
      !is.finite(grade) || grade < 0 || grade > 100)
    stop('grade must be finite and within 0..100')
  if (!is.character(group) || length(group) != 1L || is.na(group) ||
      !grepl('^[A-Za-z0-9_-]{1,20}$', group))
    stop('group must have 1..20 letters, digits, underscore or hyphen')
  list(id = as.integer(id), name = trimws(name), grade = as.numeric(grade), group = group)
}

validate_store <- function(store) {
  required <- c('id', 'name', 'grade', 'group')
  if (!is.data.frame(store) || !identical(names(store), required) ||
      !is.integer(store$id) || !is.character(store$name) ||
      !is.numeric(store$grade) || !is.character(store$group) ||
      anyDuplicated(store$id)) stop('invalid repository schema or duplicate IDs')
  if (nrow(store)) for (i in seq_len(nrow(store))) {
    validate_student(store$id[i], store$name[i], store$grade[i], store$group[i])
  }
  invisible(TRUE)
}

add_student <- function(store, id, name, grade, group) {
  validate_store(store)
  value <- validate_student(id, name, grade, group)
  if (value$id %in% store$id) stop('student ID already exists')
  next_store <- rbind(store, data.frame(id = value$id, name = value$name,
    grade = value$grade, group = value$group, stringsAsFactors = FALSE))
  validate_store(next_store)
  next_store[order(next_store$id), , drop = FALSE]
}

update_student <- function(store, id, name, grade, group) {
  validate_store(store)
  value <- validate_student(id, name, grade, group)
  index <- match(value$id, store$id)
  if (is.na(index)) stop('unknown student ID')
  modified <- store
  modified$name[index] <- value$name
  modified$grade[index] <- value$grade
  modified$group[index] <- value$group
  validate_store(modified)
  modified
}

find_student <- function(store, id) {
  validate_store(store)
  if (!is.numeric(id) || length(id) != 1L || is.na(id) || id != floor(id))
    stop('invalid student ID')
  store[store$id == id, , drop = FALSE]
}

delete_student <- function(store, id) {
  validate_store(store)
  if (!is.numeric(id) || length(id) != 1L || is.na(id) || id != floor(id))
    stop('invalid student ID')
  if (!any(store$id == id)) stop('unknown student ID')
  result <- store[store$id != id, , drop = FALSE]
  rownames(result) <- NULL
  result
}

report_students <- function(store) {
  validate_store(store)
  if (!nrow(store)) return(data.frame(group = character(0), count = integer(0),
                                       average = numeric(0)))
  groups <- sort(unique(store$group))
  data.frame(group = groups,
    count = vapply(groups, function(g) as.integer(sum(store$group == g)), integer(1)),
    average = vapply(groups, function(g) mean(store$grade[store$group == g]), numeric(1)),
    row.names = NULL, stringsAsFactors = FALSE)
}

save_store <- function(store, path) {
  validate_store(store)
  if (!is.character(path) || length(path) != 1L || is.na(path) || !nzchar(path))
    stop('invalid destination path')
  folder <- dirname(path)
  if (!dir.exists(folder)) stop('destination directory does not exist')
  stage <- tempfile('student-stage-', tmpdir = folder, fileext = '.rds')
  on.exit(unlink(stage), add = TRUE)
  saveRDS(list(schema_version = 1L, students = store), file = stage, version = 3)
  # On Windows file.rename cannot replace an existing file; use an explicit backup.
  backup <- tempfile('student-old-', tmpdir = folder, fileext = '.bak')
  had_old <- file.exists(path)
  if (had_old && !file.rename(path, backup)) stop('could not back up existing records')
  if (!file.rename(stage, path)) {
    if (had_old && !file.rename(backup, path)) stop('failed write and failed backup restoration')
    stop('could not install saved student records')
  }
  if (had_old) unlink(backup)
  invisible(path)
}

load_store <- function(path) {
  if (!file.exists(path)) stop('student data file does not exist')
  value <- tryCatch(readRDS(path), error = function(e) stop('invalid or corrupt data file'))
  if (!is.list(value) || !identical(value$schema_version, 1L)) stop('unsupported data format')
  validate_store(value$students)
  value$students
}

export_students_csv <- function(store, path) {
  validate_store(store)
  write.csv(store[order(store$id), , drop = FALSE], file = path, row.names = FALSE, fileEncoding = 'UTF-8')
  invisible(path)
}
