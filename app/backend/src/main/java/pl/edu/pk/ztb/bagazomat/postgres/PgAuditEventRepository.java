package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditLog;

/** @author Anton Gorokh */
public interface PgAuditEventRepository extends JpaRepository<AuditEvent, Long>, AuditLog {

	@Override
	default void append(AuditEntity entity, long entityId, String action, String actor, String changes) {
		insert(entity.name(), entityId, action, actor, changes);
	}

	@Modifying
	@NativeQuery("""
			insert into audit_event_ (entity_, entity_id_, action_, actor_, changes_)
			values (:entity, :entityId, :action, cast(:actor as jsonb), cast(:changes as jsonb))
			""")
	void insert(String entity, long entityId, String action, String actor, String changes);
}
