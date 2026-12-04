package pl.edu.pk.ztb.bagazomat.opening;

import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.access.CodePurpose;
import pl.edu.pk.ztb.bagazomat.api.ConflictException;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;
import pl.edu.pk.ztb.bagazomat.order.Leg;
import pl.edu.pk.ztb.bagazomat.order.LegStatus;
import pl.edu.pk.ztb.bagazomat.order.OrderStore;

import java.util.UUID;

/** @author Anton Gorokh */
@Service
class OpeningService {

	private static final String DEPOSITED = "DEPOSITED";
	private static final String COLLECTED = "COLLECTED";
	private static final String ACCESSED = "ACCESSED";
	private static final String DOOR_PENDING = "Skrytka czeka na potwierdzenie poprzedniego otwarcia.";
	private static final String NOT_OPENABLE = "Tej skrytki nie można teraz otworzyć.";
	private static final String NO_BAG_INSIDE = "Bez kończenia przechowania otworzysz tylko skrytkę, w której jest Twój bagaż.";
	private static final String NOT_CONFIRMED = "Nie udało się potwierdzić otwarcia skrytki.";

	private final OrderStore orderStore;
	private final DoorJournal doorJournal;
	private final SimulatedDoorGateway doorGateway;
	private final AuditWriter auditWriter;
	private final TransactionTemplate transactionTemplate;

	OpeningService(OrderStore orderStore, DoorJournal doorJournal, SimulatedDoorGateway doorGateway, AuditWriter auditWriter,
			TransactionTemplate transactionTemplate) {
		this.orderStore = orderStore;
		this.doorJournal = doorJournal;
		this.doorGateway = doorGateway;
		this.auditWriter = auditWriter;
		this.transactionTemplate = transactionTemplate;
	}

	OpeningView open(Jwt jwt, long reservationId, OpeningIntent intent) {
		PendingOpening opening = transactionTemplate.execute(status -> request(jwt, reservationId, intent));
		OpeningResult result = doorGateway.open(opening.id());
		if (result != OpeningResult.PENDING) {
			transactionTemplate.executeWithoutResult(status -> recordReply(opening, result));
		}
		return new OpeningView(opening.id(), opening.purpose(), opening.intent(), result);
	}

	private PendingOpening request(Jwt jwt, long reservationId, OpeningIntent intent) {
		OpenableLeg leg = lockOrder(jwt, reservationId);
		rejectPendingOpening(leg.getOrderId());
		LegStatus legStatus = doorJournal.lockCell(reservationId);
		if (intent == OpeningIntent.ACCESS) {
			rejectAccessWithoutBag(leg, legStatus);
		}
		CodePurpose purpose = purposeOf(legStatus);
		long openingId = insertOpening(jwt, reservationId, purpose);
		return new PendingOpening(openingId, leg.getOrderId(), reservationId, purpose, intent, actorOf(jwt, leg));
	}

	private void rejectAccessWithoutBag(OpenableLeg leg, LegStatus legStatus) {
		if (leg.getLeg() != Leg.STORAGE || legStatus != LegStatus.OCCUPIED) {
			throw new ConflictException(NO_BAG_INSIDE);
		}
	}

	private OpenableLeg lockOrder(Jwt jwt, long reservationId) {
		return doorJournal.lockOrderOfOpenableLeg(subjectOf(jwt), reservationId)
				.orElseThrow(NotFoundException::new);
	}

	private void rejectPendingOpening(long orderId) {
		if (doorJournal.hasPendingOpening(orderId)) {
			throw new ConflictException(DOOR_PENDING);
		}
	}

	private CodePurpose purposeOf(LegStatus legStatus) {
		return switch (legStatus) {
			case BOOKED -> CodePurpose.DROP_OFF;
			case OCCUPIED -> CodePurpose.PICK_UP;
			default -> throw new ConflictException(NOT_OPENABLE);
		};
	}

	private long insertOpening(Jwt jwt, long reservationId, CodePurpose purpose) {
		return doorJournal.requestAppOpening(reservationId, purpose, subjectOf(jwt))
				.orElseThrow(() -> new ConflictException(NOT_OPENABLE));
	}

	private AuditActor actorOf(Jwt jwt, OpenableLeg leg) {
		if (leg.getLeg() == Leg.DESTINATION) {
			return AuditActor.recipient(jwt, leg.getRecipientPhone());
		}
		return AuditActor.customer(jwt);
	}

	private void recordReply(PendingOpening opening, OpeningResult result) {
		orderStore.lockOrder(opening.orderId());
		if (result == OpeningResult.DOOR_FAILED) {
			doorJournal.markDoorFailed(opening.id());
			return;
		}
		if (opening.intent() == OpeningIntent.ACCESS) {
			confirmAccessed(opening);
			return;
		}
		confirmOpened(opening);
	}

	private void confirmAccessed(PendingOpening opening) {
		if (doorJournal.markAccessed(opening.id()) == 0) {
			throw new ConflictException(NOT_CONFIRMED);
		}
		auditWriter.write(opening.actor(), AuditEntity.RESERVATION, opening.reservationId(), ACCESSED);
	}

	private void confirmOpened(PendingOpening opening) {
		if (doorJournal.markOpened(opening.id()) == 0) {
			throw new ConflictException(NOT_CONFIRMED);
		}
		if (opening.purpose() == CodePurpose.DROP_OFF) {
			writeLegEvent(opening, DEPOSITED, LegStatus.BOOKED, LegStatus.OCCUPIED);
			return;
		}
		writeLegEvent(opening, COLLECTED, LegStatus.OCCUPIED, LegStatus.COMPLETED);
		orderStore.markCompleted(opening.orderId());
	}

	private void writeLegEvent(PendingOpening opening, String action, LegStatus previous, LegStatus next) {
		auditWriter.write(opening.actor(), AuditEntity.RESERVATION, opening.reservationId(), action,
				new AuditChange("status_", previous.name(), next.name()));
	}

	private UUID subjectOf(Jwt jwt) {
		return UUID.fromString(jwt.getSubject());
	}
}
