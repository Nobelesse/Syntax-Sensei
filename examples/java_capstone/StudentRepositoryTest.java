import java.nio.file.*;
import java.util.*;

public final class StudentRepositoryTest {
    static int tests = 0;
    static void check(boolean condition, String message) {
        tests++;
        if (!condition) throw new AssertionError(message);
    }
    static void expectsError(Runnable action) {
        boolean failed = false;
        try { action.run(); } catch (IllegalArgumentException expected) { failed = true; }
        check(failed, "Expected validation error");
    }
    public static void main(String[] args) throws Exception {
        StudentRepository repo = new StudentRepository();
        check(repo.size() == 0, "fresh repo empty");
        check(repo.averageScore().isEmpty(), "empty average not zero");
        expectsError(() -> new Student(-1, "Ada", 80));
        expectsError(() -> new Student(2, "  ", 80));
        expectsError(() -> new Student(2, "Ada", 101));
        repo.add(new Student(3, "Lin", 70));
        repo.add(new Student(1, "Ada, \"quoted\"", 95));
        check(repo.size() == 2, "added two");
        check(repo.all().get(0).id() == 1, "order is stable");
        expectsError(() -> repo.add(new Student(1,"Duplicate",70)));
        check(repo.find(3).name().equals("Lin"), "search");
        check(repo.averageScore().orElseThrow() == 82.5, "mean");
        check(repo.topScorers(1).get(0).id() == 1, "ranking");
        repo.updateScore(3,100);
        check(repo.topScorers(1).get(0).id() == 3, "score update");
        expectsError(() -> repo.updateScore(10, 20));
        Path temp = Files.createTempDirectory("java-capstone-");
        try {
            Path file = temp.resolve("nested/students.txt");
            repo.save(file);
            StudentRepository restored = StudentRepository.load(file);
            check(restored.all().equals(repo.all()), "persistence round trip");
            Path csv = temp.resolve("students.csv"); restored.exportCsv(csv);
            String csvContent = Files.readString(csv);
            check(csvContent.startsWith("id,name,score"), "CSV header");
            check(csvContent.contains("\"\"quoted\"\""), "CSV quotes escaped");
            check(restored.remove(3), "remove existing");
            check(!restored.remove(3), "remove absent");
            check(restored.size()==1, "size after deletion");
            Files.writeString(file, "broken-header");
            boolean invalid = false;
            try { StudentRepository.load(file); } catch (java.io.IOException e) { invalid = true; }
            check(invalid, "reject corrupt file");
        } finally { try (var paths = Files.walk(temp)) { paths.sorted(Comparator.reverseOrder()).forEach(p -> { try { Files.deleteIfExists(p); } catch (Exception ignored) {} }); } }
        System.out.println("PASS: Java capstone " + tests + " checks");
    }
}
