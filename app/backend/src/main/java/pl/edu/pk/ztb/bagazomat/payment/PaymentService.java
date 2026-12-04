package pl.edu.pk.ztb.bagazomat.payment;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.access.AccessCodeService;
import pl.edu.pk.ztb.bagazomat.api.ConflictException;
import pl.edu.pk.ztb.bagazomat.api.InvalidRequestException;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.api.StoreErrors;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;
import pl.edu.pk.ztb.bagazomat.order.OrderStatus;
import pl.edu.pk.ztb.bagazomat.order.OrderStore;
import pl.edu.pk.ztb.bagazomat.order.OrderType;
import pl.edu.pk.ztb.bagazomat.order.OwnOrder;

import java.math.BigDecimal;
import java.util.UUID;

/** @author Anton Gorokh */
@Service
class PaymentService {

	private static final int MAX_ATTEMPTS = 3;
	private static final String PROVIDER = "MOCK";
	private static final String PAID = "PAID";
	private static final String NOT_PAYABLE = "Tego zamówienia nie można już opłacić.";

	private final PaymentLedger paymentLedger;
	private final OrderStore orderStore;
	private final AccessCodeService accessCodeService;
	private final AuditWriter auditWriter;
	private final StoreErrors storeErrors;
	private final TransactionTemplate transactionTemplate;

	PaymentService(PaymentLedger paymentLedger, OrderStore orderStore, AccessCodeService accessCodeService, AuditWriter auditWriter, StoreErrors storeErrors,
			TransactionTemplate transactionTemplate) {
		this.paymentLedger = paymentLedger;
		this.orderStore = orderStore;
		this.accessCodeService = accessCodeService;
		this.auditWriter = auditWriter;
		this.storeErrors = storeErrors;
		this.transactionTemplate = transactionTemplate;
	}

	PaymentView pay(Jwt jwt, long orderId, MockPayment request) {
		if (request.result() == null) {
			throw new InvalidRequestException();
		}
		return payWithRetry(jwt, orderId, request.result());
	}

	private PaymentView payWithRetry(Jwt jwt, long orderId, MockPayment.Result result) {
		for (int attempt = 1; ; attempt++) {
			try {
				return transactionTemplate.execute(status -> settle(jwt, orderId, result));
			} catch (DataIntegrityViolationException exception) {
				if (attempt == MAX_ATTEMPTS || !storeErrors.isCodeCollision(exception)) {
					throw exception;
				}
			}
		}
	}

	private PaymentView settle(Jwt jwt, long orderId, MockPayment.Result result) {
		OrderType type = lockOrder(jwt, orderId);
		BigDecimal amount = payableAmount(orderId);
		long chargeId = paymentLedger.start(orderId, PaymentKind.CHARGE, amount, PROVIDER);
		if (result == MockPayment.Result.FAILURE) {
			paymentLedger.fail(chargeId);
			return new PaymentView(chargeId, PaymentStatus.FAILED, amount);
		}
		capture(jwt, orderId, type, chargeId);
		return new PaymentView(chargeId, PaymentStatus.COMPLETED, amount);
	}

	private OrderType lockOrder(Jwt jwt, long orderId) {
		return orderStore.lockOwnOrder(UUID.fromString(jwt.getSubject()), orderId)
				.map(OwnOrder::getType)
				.orElseThrow(NotFoundException::new);
	}

	private BigDecimal payableAmount(long orderId) {
		return paymentLedger.findPayableAmount(orderId)
				.orElseThrow(() -> new ConflictException(NOT_PAYABLE));
	}

	private void capture(Jwt jwt, long orderId, OrderType type, long chargeId) {
		paymentLedger.complete(chargeId, "%s-%010d".formatted(PROVIDER, chargeId));
		orderStore.markPaid(orderId);
		accessCodeService.issueOrderCodes(orderId, type);
		auditWriter.write(AuditActor.customer(jwt), AuditEntity.ORDER, orderId, PAID,
				new AuditChange("status_", OrderStatus.AWAITING_PAYMENT.name(), OrderStatus.PAID.name()));
	}
}
