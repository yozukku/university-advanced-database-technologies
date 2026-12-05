package pl.edu.pk.ztb.bagazomat.customer;

import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface CustomerDirectory {

	boolean existsByKeycloakId(UUID keycloakId);

	Optional<String> findPhone(UUID keycloakId);
}
