package pl.edu.pk.ztb.bagazomat.opening;

import pl.edu.pk.ztb.bagazomat.access.CodePurpose;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;

/** @author Anton Gorokh */
record PendingOpening(long id, long orderId, long reservationId, CodePurpose purpose, OpeningIntent intent, AuditActor actor) {
}
