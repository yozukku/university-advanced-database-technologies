package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.customer.CustomerDirectory;

import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface PgCustomerRepository extends JpaRepository<Customer, Long>, CustomerDirectory {

	@Override
	@NativeQuery("select exists (select 1 from customer_ where keycloak_id_ = :keycloakId)")
	boolean existsByKeycloakId(UUID keycloakId);

	@Override
	@NativeQuery("select phone_ from customer_ where keycloak_id_ = :keycloakId")
	Optional<String> findPhone(UUID keycloakId);
}
