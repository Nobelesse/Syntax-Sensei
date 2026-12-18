import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;

/** Offline repository with deterministic ordering, validation, and safe persistence. */
public final class StudentRepository {
    private final SortedMap<Integer,Student> students = new TreeMap<>();

    public void add(Student student) {
        Objects.requireNonNull(student);
        if (students.containsKey(student.id())) throw new IllegalArgumentException("Duplicate ID");
        students.put(student.id(), student);
    }
    public Student find(int id) { return students.get(id); }
    public boolean remove(int id) { return students.remove(id) != null; }
    public int size() { return students.size(); }
    public List<Student> all() { return List.copyOf(students.values()); }
    public OptionalDouble averageScore() { return students.values().stream().mapToInt(Student::score).average(); }
    public List<Student> topScorers(int limit) {
        if (limit < 0) throw new IllegalArgumentException("limit");
        return students.values().stream().sorted(Comparator.comparingInt(Student::score).reversed()
            .thenComparingInt(Student::id)).limit(limit).toList();
    }
    public void updateScore(int id, int score) {
        Student current = students.get(id);
        if (current == null) throw new IllegalArgumentException("Unknown student");
        students.put(id, new Student(id, current.name(), score));
    }
    public void save(Path file) throws IOException {
        Path absolute = file.toAbsolutePath();
        Path parent = absolute.getParent();
        Files.createDirectories(parent);
        Path temporary = Files.createTempFile(parent, "students-", ".tmp");
        try {
            List<String> rows = new ArrayList<>();
            rows.add("STUDENT_RECORDS_V1");
            for (Student s: students.values()) {
                String encoded = Base64.getEncoder().encodeToString(s.name().getBytes(StandardCharsets.UTF_8));
                rows.add(s.id() + "\t" + encoded + "\t" + s.score());
            }
            Files.write(temporary, rows, StandardCharsets.UTF_8);
            try { Files.move(temporary, absolute, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING); }
            catch (AtomicMoveNotSupportedException e) { Files.move(temporary, absolute, StandardCopyOption.REPLACE_EXISTING); }
        } finally { Files.deleteIfExists(temporary); }
    }
    public static StudentRepository load(Path file) throws IOException {
        StudentRepository result = new StudentRepository();
        if (!Files.exists(file)) return result;
        List<String> rows = Files.readAllLines(file, StandardCharsets.UTF_8);
        if (rows.isEmpty() || !rows.get(0).equals("STUDENT_RECORDS_V1")) throw new IOException("Invalid file header");
        for (int line = 1; line < rows.size(); line++) {
            String[] parts = rows.get(line).split("\\t", -1);
            if (parts.length != 3) throw new IOException("Invalid row " + line);
            try {
                int id = Integer.parseInt(parts[0]);
                String name = new String(Base64.getDecoder().decode(parts[1]), StandardCharsets.UTF_8);
                int score = Integer.parseInt(parts[2]);
                result.add(new Student(id, name, score));
            } catch (RuntimeException ex) { throw new IOException("Invalid student row " + line, ex); }
        }
        return result;
    }
    public void exportCsv(Path file) throws IOException {
        List<String> rows = new ArrayList<>();
        rows.add("id,name,score");
        for (Student s: students.values()) {
            String escaped = s.name().replace("\"", "\"\"");
            rows.add(s.id() + ",\"" + escaped + "\"," + s.score());
        }
        Files.write(file, rows, StandardCharsets.UTF_8);
    }
}
