package pl.edu.pk.ztb.bagazomat.order;

import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.access.AccessCodeStore;
import pl.edu.pk.ztb.bagazomat.api.ConflictException;
import pl.edu.pk.ztb.bagazomat.api.InvalidRequestException;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;
import pl.edu.pk.ztb.bagazomat.lockermat.LockerSchedule;
import pl.edu.pk.ztb.bagazomat.lockermat.LockerSchedules;
import pl.edu.pk.ztb.bagazomat.opening.DoorJournal;
import pl.edu.pk.ztb.bagazomat.payment.MockPayment;
import pl.edu.pk.ztb.bagazomat.payment.PaymentKind;
import pl.edu.pk.ztb.bagazomat.payment.PaymentLedger;
import pl.edu.pk.ztb.bagazomat.payment.PaymentStatus;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import java.util.stream.IntStream;

/** @author Anton Gorokh */
@Service
class ExtensionService {

	private static final int OPTIONS = 3;
	private static final Duration LONGEST_STORAGE = Duration.ofDays(14);
	private static final String PROVIDER = "MOCK";
	private static final String EXTENDED = "EXTENDED";
	private static final String NOT_EXTENDABLE = "Tego przechowania nie można już przedłużyć.";
	private static final String DOOR_PENDING = "Skrytka czeka na potwierdzenie otwarcia. Spróbuj za chwilę.";
	private static final String ALREADY_PASSED = "Ten termin już minął.";
	private static final String TOO_LONG = "Skrytkę zarezerwujesz najwyżej na 14 dni.";
	private static final String CLOSED = "Punkt jest wtedy zamknięty.";
	private static final String TAKEN = "Skrytka jest już zarezerwowana na ten czas.";

	private final OrderStore orderStore;
	private final ReservationStore reservationStore;
	private final AccessCodeStore accessCodeStore;
	private final DoorJournal doorJournal;
	private final PaymentLedger paymentLedger;
	private final LockerSchedules lockerSchedules;
	private final AuditWriter auditWriter;
	private final TransactionTemplate transactionTemplate;

	ExtensionService(OrderStore orderStore, ReservationStore reservationStore, AccessCodeStore accessCodeStore, DoorJournal doorJournal,
			PaymentLedger paymentLedger, LockerSchedules lockerSchedules, AuditWriter auditWriter, TransactionTemplate transactionTemplate) {
		this.orderStore = orderStore;
		this.reservationStore = reservationStore;
		this.accessCodeStore = accessCodeStore;
		this.doorJournal = doorJournal;
		this.paymentLedger = paymentLedger;
		this.lockerSchedules = lockerSchedules;
		this.auditWriter = auditWriter;
		this.transactionTemplate = transactionTemplate;
	}

	List<ExtensionOption> findOptions(Jwt jwt, long orderId) {
		ExtendableLeg leg = reservationStore.findExtendableLeg(subjectOf(jwt), orderId)
				.orElseThrow(NotFoundException::new);
		LockerSchedule schedule = lockerSchedules.of(leg.getLockermatId());
		return IntStream.rangeClosed(1, OPTIONS)
				.mapToObj(days -> evaluate(leg, schedule, days))
				.toList();
	}

	ExtensionView extend(Jwt jwt, long orderId, ExtensionRequest request) {
		if (request.days() == null || request.days() < 1 || request.days() > OPTIONS || request.result() == null) {
			throw new InvalidRequestException();
		}
		return transactionTemplate.execute(status -> settle(jwt, orderId, request.days(), request.result()));
	}

	private ExtensionView settle(Jwt jwt, long orderId, int days, MockPayment.Result result) {
		ExtendableLeg leg = lockLeg(jwt, orderId);
		ExtensionOption option = evaluate(leg, lockerSchedules.of(leg.getLockermatId()), days);
		if (!option.available()) {
			throw new ConflictException(option.reason());
		}
		long paymentId = paymentLedger.start(orderId, PaymentKind.EXTENSION, option.price(), PROVIDER);
		if (result == MockPayment.Result.FAILURE) {
			paymentLedger.fail(paymentId);
			return new ExtensionView(paymentId, PaymentStatus.FAILED, option.price(), leg.getTo());
		}
		moveEnd(jwt, leg, option.to());
		paymentLedger.complete(paymentId, "%s-%010d".formatted(PROVIDER, paymentId));
		return new ExtensionView(paymentId, PaymentStatus.COMPLETED, option.price(), option.to());
	}

	private ExtendableLeg lockLeg(Jwt jwt, long orderId) {
		OrderStatus status = orderStore.lockStorageOrder(subjectOf(jwt), orderId)
				.orElseThrow(NotFoundException::new);
		if (status != OrderStatus.PAID) {
			throw new ConflictException(NOT_EXTENDABLE);
		}
		if (doorJournal.hasPendingOpening(orderId)) {
			throw new ConflictException(DOOR_PENDING);
		}
		ExtendableLeg leg = reservationStore.findExtendableLeg(subjectOf(jwt), orderId)
				.orElseThrow(() -> new ConflictException(NOT_EXTENDABLE));
		doorJournal.lockCell(leg.getReservationId());
		return leg;
	}

	private ExtensionOption evaluate(ExtendableLeg leg, LockerSchedule schedule, int days) {
		Instant to = leg.getTo().plus(Duration.ofDays(days));
		BigDecimal price = leg.getPricePerDay().multiply(BigDecimal.valueOf(days));
		String reason = rejectionOf(leg, schedule, to);
		return new ExtensionOption(days, to, price, reason == null, reason);
	}

	private String rejectionOf(ExtendableLeg leg, LockerSchedule schedule, Instant to) {
		if (!to.isAfter(Instant.now())) {
			return ALREADY_PASSED;
		}
		if (Duration.between(leg.getFrom(), to).compareTo(LONGEST_STORAGE) > 0) {
			return TOO_LONG;
		}
		if (!schedule.isOpenAt(LockerSchedule.lastMinuteOf(to))) {
			return CLOSED;
		}
		if (reservationStore.overlapsOtherLeg(leg.getReservationId(), leg.getTo(), to)) {
			return TAKEN;
		}
		return null;
	}

	private void moveEnd(Jwt jwt, ExtendableLeg leg, Instant to) {
		reservationStore.moveEnd(leg.getReservationId(), to);
		accessCodeStore.extendValidity(leg.getReservationId(), to);
		auditWriter.write(AuditActor.customer(jwt), AuditEntity.RESERVATION, leg.getReservationId(), EXTENDED,
				new AuditChange("to_", leg.getTo().toString(), to.toString()));
	}

	private UUID subjectOf(Jwt jwt) {
		return UUID.fromString(jwt.getSubject());
	}
}
