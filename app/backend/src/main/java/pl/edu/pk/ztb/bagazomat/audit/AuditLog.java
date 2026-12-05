package pl.edu.pk.ztb.bagazomat.audit;

/** @author Anton Gorokh */
public interface AuditLog {

	void append(AuditEntity entity, long entityId, String action, String actor, String changes);
}
