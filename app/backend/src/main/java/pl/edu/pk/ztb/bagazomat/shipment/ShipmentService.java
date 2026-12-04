package pl.edu.pk.ztb.bagazomat.shipment;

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
import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.lockermat.LockerDirectory;
import pl.edu.pk.ztb.bagazomat.order.Leg;
import pl.edu.pk.ztb.bagazomat.order.OrderStatus;
import pl.edu.pk.ztb.bagazomat.order.OrderStore;
import pl.edu.pk.ztb.bagazomat.order.ReservationStore;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.UUID;
import java.util.regex.Pattern;

/** @author Anton Gorokh */
@Service
public class ShipmentService {

	private static final int MAX_ATTEMPTS = 3;
	private static final Duration DROP_OFF_WINDOW = Duration.ofDays(1);
	private static final Duration DELIVERY_WINDOW = Duration.ofDays(3);
	private static final Pattern POLISH_PHONE = Pattern.compile("^\\+48[1-9][0-9]{8}$");
	private static final String CREATED = "CREATED";
	private static final String NO_ORIGIN_CELL = "W punkcie nadania nie ma teraz wolnej skrytki w tym rozmiarze. Wybierz inny punkt lub rozmiar.";
	private static final String NO_DESTINATION_CELL = "W punkcie odbioru nie ma wolnej skrytki w tym rozmiarze. Wybierz inny punkt lub rozmiar.";

	private final ShipmentStore shipmentStore;
	private final OrderStore orderStore;
	private final ReservationStore reservationStore;
	private final LockerDirectory lockerDirectory;
	private final AuditWriter auditWriter;
	private final StoreErrors storeErrors;
	private final TransactionTemplate transactionTemplate;

	public ShipmentService(ShipmentStore shipmentStore, OrderStore orderStore, ReservationStore reservationStore, LockerDirectory lockerDirectory,
			AuditWriter auditWriter, StoreErrors storeErrors, TransactionTemplate transactionTemplate) {
		this.shipmentStore = shipmentStore;
		this.orderStore = orderStore;
		this.reservationStore = reservationStore;
		this.lockerDirectory = lockerDirectory;
		this.auditWriter = auditWriter;
		this.storeErrors = storeErrors;
		this.transactionTemplate = transactionTemplate;
	}

	OutgoingShipment create(Jwt jwt, NewShipment request) {
		NewShipment shipment = validate(request);
		long orderId = sendWithRetry(jwt, shipment);
		return shipmentStore.findOutgoing(subjectOf(jwt), orderId)
				.orElseThrow(NotFoundException::new);
	}

	List<OutgoingShipment> findOutgoing(Jwt jwt) {
		return shipmentStore.findOutgoing(subjectOf(jwt));
	}

	List<IncomingShipment> findIncoming(Jwt jwt) {
		return shipmentStore.findIncoming(subjectOf(jwt));
	}

	public IncomingShipment findIncoming(Jwt jwt, long orderId) {
		return shipmentStore.findIncoming(subjectOf(jwt), orderId)
				.orElseThrow(NotFoundException::new);
	}

	private NewShipment validate(NewShipment request) {
		if (request.originLockermatId() == null || request.destinationLockermatId() == null || request.size() == null
				|| request.originLockermatId().equals(request.destinationLockermatId()) || request.recipientName() == null || request.recipientPhone() == null) {
			throw new InvalidRequestException();
		}
		String name = request.recipientName().strip().replaceAll("\\s+", " ");
		String phone = request.recipientPhone().replaceAll("[\\s-]", "");
		if (name.length() < 2 || !POLISH_PHONE.matcher(phone).matches()) {
			throw new InvalidRequestException();
		}
		return new NewShipment(request.originLockermatId(), request.destinationLockermatId(), request.size(), name, phone);
	}

	private long sendWithRetry(Jwt jwt, NewShipment shipment) {
		for (int attempt = 1; ; attempt++) {
			try {
				return transactionTemplate.execute(status -> send(jwt, shipment));
			} catch (DataIntegrityViolationException exception) {
				if (attempt == MAX_ATTEMPTS || !storeErrors.isBookingRace(exception)) {
					throw exception;
				}
			}
		}
	}

	private long send(Jwt jwt, NewShipment shipment) {
		Instant now = Instant.now().truncatedTo(ChronoUnit.SECONDS);
		long orderId = orderStore.createShipmentOrder(subjectOf(jwt), shipment.size())
				.orElseThrow(InvalidRequestException::new);
		shipmentStore.create(orderId, shipment.recipientName(), shipment.recipientPhone(), BigDecimal.ZERO);
		bookLeg(orderId, shipment.size(), shipment.originLockermatId(), Leg.ORIGIN, now, now.plus(DROP_OFF_WINDOW), NO_ORIGIN_CELL);
		bookLeg(orderId, shipment.size(), shipment.destinationLockermatId(), Leg.DESTINATION, now, now.plus(DELIVERY_WINDOW), NO_DESTINATION_CELL);
		auditWriter.write(AuditActor.customer(jwt), AuditEntity.ORDER, orderId, CREATED,
				new AuditChange("status_", null, OrderStatus.AWAITING_PAYMENT.name()));
		return orderId;
	}

	private void bookLeg(long orderId, CellSize size, long lockermatId, Leg leg, Instant from, Instant to, String noCell) {
		long cellId = lockerDirectory.findFreeCell(lockermatId, size.name(), from, to)
				.orElseThrow(() -> new ConflictException(noCell));
		reservationStore.book(orderId, size, cellId, leg, from, to);
	}

	private UUID subjectOf(Jwt jwt) {
		return UUID.fromString(jwt.getSubject());
	}
}
