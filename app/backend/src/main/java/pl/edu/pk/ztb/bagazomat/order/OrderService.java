package pl.edu.pk.ztb.bagazomat.order;

import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.api.ConflictException;
import pl.edu.pk.ztb.bagazomat.api.InvalidRequestException;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.api.StoreErrors;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;
import pl.edu.pk.ztb.bagazomat.lockermat.LockerDirectory;
import pl.edu.pk.ztb.bagazomat.lockermat.LockerSchedule;
import pl.edu.pk.ztb.bagazomat.lockermat.LockerSchedules;

import java.util.List;
import java.util.UUID;

/** @author Anton Gorokh */
@Service
class OrderService {

	private static final int MAX_ATTEMPTS = 3;
	private static final String CREATED = "CREATED";
	private static final String NO_FREE_CELL = "Brak wolnej skrytki w tym rozmiarze i terminie. Wybierz inny termin lub punkt.";
	private static final String CLOSED_AT_DROP_OFF = "Punkt jest zamknięty w chwili rozpoczęcia. O tej godzinie nie zostawisz bagażu.";
	private static final String CLOSED_AT_PICK_UP = "Punkt jest zamknięty przed końcem rezerwacji. O tej godzinie nie odbierzesz bagażu.";

	private final OrderStore orderStore;
	private final ReservationStore reservationStore;
	private final LockerDirectory lockerDirectory;
	private final LockerSchedules lockerSchedules;
	private final AuditWriter auditWriter;
	private final StoreErrors storeErrors;
	private final TransactionTemplate transactionTemplate;

	OrderService(OrderStore orderStore, ReservationStore reservationStore, LockerDirectory lockerDirectory, LockerSchedules lockerSchedules, AuditWriter auditWriter,
			StoreErrors storeErrors, TransactionTemplate transactionTemplate) {
		this.orderStore = orderStore;
		this.reservationStore = reservationStore;
		this.lockerDirectory = lockerDirectory;
		this.lockerSchedules = lockerSchedules;
		this.auditWriter = auditWriter;
		this.storeErrors = storeErrors;
		this.transactionTemplate = transactionTemplate;
	}

	OrderView create(Jwt jwt, NewOrder request) {
		validate(request);
		rejectClosedHours(request);
		long orderId = bookWithRetry(jwt, request);
		return find(jwt, orderId);
	}

	List<OrderView> findAll(Jwt jwt) {
		return orderStore.findStorageOrders(subjectOf(jwt));
	}

	OrderView find(Jwt jwt, long id) {
		return orderStore.findStorageOrder(subjectOf(jwt), id)
				.orElseThrow(NotFoundException::new);
	}

	List<OrderEvent> findHistory(Jwt jwt, long id) {
		if (!orderStore.isOwnerOrRecipient(subjectOf(jwt), id)) {
			throw new NotFoundException();
		}
		return orderStore.findHistory(id);
	}

	private void validate(NewOrder request) {
		if (request.lockermatId() == null || request.size() == null || request.from() == null || request.to() == null
				|| !request.from().isBefore(request.to())) {
			throw new InvalidRequestException();
		}
	}

	private void rejectClosedHours(NewOrder request) {
		LockerSchedule schedule = lockerSchedules.of(request.lockermatId());
		if (!schedule.isOpenAt(request.from())) {
			throw new ConflictException(CLOSED_AT_DROP_OFF);
		}
		if (!schedule.isOpenAt(LockerSchedule.lastMinuteOf(request.to()))) {
			throw new ConflictException(CLOSED_AT_PICK_UP);
		}
	}

	private long bookWithRetry(Jwt jwt, NewOrder request) {
		for (int attempt = 1; ; attempt++) {
			try {
				return transactionTemplate.execute(status -> book(jwt, request));
			} catch (DataIntegrityViolationException exception) {
				if (attempt == MAX_ATTEMPTS || !storeErrors.isBookingRace(exception)) {
					throw exception;
				}
			}
		}
	}

	private long book(Jwt jwt, NewOrder request) {
		long orderId = insertOrder(jwt, request);
		long cellId = pickCell(request);
		reservationStore.book(orderId, request.size(), cellId, Leg.STORAGE, request.from(), request.to());
		auditWriter.write(AuditActor.customer(jwt), AuditEntity.ORDER, orderId, CREATED,
				new AuditChange("status_", null, OrderStatus.AWAITING_PAYMENT.name()));
		return orderId;
	}

	private long insertOrder(Jwt jwt, NewOrder request) {
		return orderStore.createStorageOrder(subjectOf(jwt), request.size(), request.from(), request.to())
				.orElseThrow(InvalidRequestException::new);
	}

	private long pickCell(NewOrder request) {
		return lockerDirectory.findFreeCell(request.lockermatId(), request.size().name(), request.from(), request.to())
				.orElseThrow(() -> new ConflictException(NO_FREE_CELL));
	}

	private UUID subjectOf(Jwt jwt) {
		return UUID.fromString(jwt.getSubject());
	}
}
