package pl.edu.pk.ztb.bagazomat;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Stream;

/** @author Anton Gorokh */
class PortBoundaryTests {

	private static final Path SOURCES = Path.of("src/main/java/pl/edu/pk/ztb/bagazomat");
	private static final Path ADAPTER = SOURCES.resolve("postgres");
	private static final List<String> STORAGE_IMPORTS = List.of("import jakarta.persistence.", "import org.hibernate.", "import org.springframework.data.",
			"import org.springframework.jdbc.", "import java.sql.", "import pl.edu.pk.ztb.bagazomat.postgres.");

	@Test
	void keepsApplicationIndependentOfTheDatabase() throws IOException {
		List<String> violations;
		try (Stream<Path> files = Files.walk(SOURCES)) {
			violations = files.filter(file -> file.toString().endsWith(".java") && !file.startsWith(ADAPTER))
					.flatMap(this::storageImportsOf)
					.toList();
		}

		Assertions.assertEquals(List.of(), violations);
	}

	private Stream<String> storageImportsOf(Path file) {
		try {
			return Files.readAllLines(file).stream()
					.filter(line -> STORAGE_IMPORTS.stream().anyMatch(line::startsWith))
					.map(line -> file.getFileName() + ": " + line);
		} catch (IOException exception) {
			throw new IllegalStateException(exception);
		}
	}
}
