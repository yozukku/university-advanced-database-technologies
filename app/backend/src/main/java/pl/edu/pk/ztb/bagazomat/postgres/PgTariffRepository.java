package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;

/** @author Anton Gorokh */
public interface PgTariffRepository extends JpaRepository<Tariff, Long> {
}
