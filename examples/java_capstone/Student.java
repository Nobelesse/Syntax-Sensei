import java.util.Objects;

/** Immutable validated domain object; reject invalid names and marks. */
public record Student(int id, String name, int score) {
    public Student {
        if (id <= 0) throw new IllegalArgumentException("ID must be positive");
        Objects.requireNonNull(name, "name");
        name = name.strip();
        if (name.isEmpty() || name.length() > 80 || name.contains("\n") || name.contains("\r"))
            throw new IllegalArgumentException("Invalid name");
        if (score < 0 || score > 100) throw new IllegalArgumentException("Score must be 0–100");
    }
}
