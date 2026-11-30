package pl.edu.pk.ztb.bagazomat.order;

import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;

/** @author Anton Gorokh */
@Component
class OrderExpiryJob {

	private static final String JOB = "expire-orders";
	private static final String EXPIRED = "EXPIRED";

	private final OrderStore orderStore;
	private final ReservationStore reservationStore;
	private final AuditWriter auditWriter;
	private final TransactionTemplate transactionTemplate;

	OrderExpiryJob(OrderStore orderStore, ReservationStore reservationStore, AuditWriter auditWriter, TransactionTemplate transactionTemplate) {
		this.orderStore = orderStore;
		this.reservationStore = reservationStore;
		this.auditWriter = auditWriter;
		this.transactionTemplate = transactionTemplate;
	}

	@Scheduled(cron = "${bagazomat.orders.expiry-cron}")
	void expireOverdueOrders() {
		for (long orderId : orderStore.findOverdueOrderIds()) {
			transactionTemplate.executeWithoutResult(status -> expire(orderId));
		}
	}

	private void expire(long orderId) {
		orderStore.lockOrder(orderId);
		if (orderStore.markExpired(orderId) == 0) {
			return;
		}
		reservationStore.cancelBookedLegs(orderId);
		auditWriter.write(AuditActor.system(JOB), AuditEntity.ORDER, orderId, EXPIRED,
				new AuditChange("status_", OrderStatus.AWAITING_PAYMENT.name(), OrderStatus.EXPIRED.name()));
	}
}
