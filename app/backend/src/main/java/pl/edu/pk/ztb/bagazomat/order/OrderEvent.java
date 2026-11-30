package pl.edu.pk.ztb.bagazomat.order;

import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;

import java.time.Instant;

/** @author Anton Gorokh */
public interface OrderEvent {

	Long getId();

	Instant getAt();

	AuditEntity getEntity();

	String getAction();

	AuditActor.Kind getActorKind();
}
