package pl.edu.pk.ztb.bagazomat.order;

import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.access.AccessCodeStore;
import pl.edu.pk.ztb.bagazomat.api.ConflictException;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;
import pl.edu.pk.ztb.bagazomat.opening.DoorJournal;
import pl.edu.pk.ztb.bagazomat.payment.RefundService;

import java.math.BigDecimal;
import java.util.UUID;

/** @author Anton Gorokh */
@Service
class OrderCancellationService {

	private static final String CANCELLED = "CANCELLED";
	private static final String DOOR_PENDING = "Skrytka czeka na potwierdzenie otwarcia. Tego zamówienia nie można teraz anulować.";
	private static final String NOT_CANCELLABLE = "Tego zamówienia nie można już anulować.";

	private final OrderStore orderStore;
	private final ReservationStore reservationStore;
	private final AccessCodeStore accessCodeStore;
	private final DoorJournal doorJournal;
	private final RefundService refundService;
	private final AuditWriter auditWriter;
	private final TransactionTemplate transactionTemplate;

	OrderCancellationService(OrderStore orderStore, ReservationStore reservationStore, AccessCodeStore accessCodeStore, DoorJournal doorJournal,
			RefundService refundService, AuditWriter auditWriter, TransactionTemplate transactionTemplate) {
		this.orderStore = orderStore;
		this.reservationStore = reservationStore;
		this.accessCodeStore = accessCodeStore;
		this.doorJournal = doorJournal;
		this.refundService = refundService;
		this.auditWriter = auditWriter;
		this.transactionTemplate = transactionTemplate;
	}

	CancelledOrder cancel(Jwt jwt, long orderId) {
		return transactionTemplate.execute(status -> cancelOrder(jwt, orderId));
	}

	private CancelledOrder cancelOrder(Jwt jwt, long orderId) {
		OrderStatus previous = lockOrder(jwt, orderId);
		rejectPendingOpening(orderId);
		markCancelled(orderId);
		reservationStore.cancelBookedLegs(orderId);
		accessCodeStore.revokeActiveCodes(orderId);

		AuditActor actor = AuditActor.customer(jwt);
		auditWriter.write(actor, AuditEntity.ORDER, orderId, CANCELLED,
				new AuditChange("status_", previous.name(), OrderStatus.CANCELLED.name()));
		BigDecimal refund = refundService.refundCaptures(actor, orderId);
		return new CancelledOrder(orderId, OrderStatus.CANCELLED, refund);
	}

	private OrderStatus lockOrder(Jwt jwt, long orderId) {
		return orderStore.lockOwnOrder(UUID.fromString(jwt.getSubject()), orderId)
				.map(OwnOrder::getStatus)
				.orElseThrow(NotFoundException::new);
	}

	private void rejectPendingOpening(long orderId) {
		if (doorJournal.hasPendingOpening(orderId)) {
			throw new ConflictException(DOOR_PENDING);
		}
	}

	private void markCancelled(long orderId) {
		if (orderStore.markCancelled(orderId) == 0) {
			throw new ConflictException(NOT_CANCELLABLE);
		}
	}
}
