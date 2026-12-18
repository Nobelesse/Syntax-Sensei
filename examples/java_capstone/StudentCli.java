import java.nio.file.Path;
import java.util.Scanner;

/** Deliberately simple console UI: business logic stays in StudentRepository. */
public final class StudentCli {
    public static void main(String[] args) throws Exception {
        Path path = Path.of(args.length == 0 ? "student-records.txt" : args[0]);
        StudentRepository repo = StudentRepository.load(path);
        try (Scanner scanner = new Scanner(System.in)) {
            while (true) {
                System.out.println("1 Add | 2 List | 3 Average | 4 Export | 5 Exit");
                if (!scanner.hasNextLine()) break;
                String choice = scanner.nextLine().strip();
                if (choice.equals("5")) break;
                try {
                    switch (choice) {
                        case "1" -> {
                            System.out.print("ID: "); int id = Integer.parseInt(scanner.nextLine().strip());
                            System.out.print("Name: "); String name = scanner.nextLine();
                            System.out.print("Score: "); int score = Integer.parseInt(scanner.nextLine().strip());
                            repo.add(new Student(id,name,score)); repo.save(path);
                            System.out.println("Saved");
                        }
                        case "2" -> repo.all().forEach(System.out::println);
                        case "3" -> System.out.println("Average: " + (repo.averageScore().isPresent()
                            ? String.format(java.util.Locale.ROOT,"%.2f",repo.averageScore().getAsDouble()) : "N/A"));
                        case "4" -> { repo.exportCsv(path.resolveSibling("students-export.csv")); System.out.println("Exported"); }
                        default -> System.out.println("Choose 1–5");
                    }
                } catch (IllegalArgumentException ex) { System.out.println("Invalid entry: " + ex.getMessage()); }
            }
        }
    }
}
