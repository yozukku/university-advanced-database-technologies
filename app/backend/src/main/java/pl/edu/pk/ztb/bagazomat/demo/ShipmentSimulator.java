package pl.edu.pk.ztb.bagazomat.demo;

import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;
import pl.edu.pk.ztb.bagazomat.access.AccessCodeService;
import pl.edu.pk.ztb.bagazomat.api.ConflictException;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.api.StoreErrors;
import pl.edu.pk.ztb.bagazomat.audit.AuditActor;
import pl.edu.pk.ztb.bagazomat.audit.AuditChange;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.audit.AuditWriter;
import pl.edu.pk.ztb.bagazomat.customer.CustomerDirectory;
import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.order.LegStatus;
import pl.edu.pk.ztb.bagazomat.order.OrderStatus;
import pl.edu.pk.ztb.bagazomat.shipment.IncomingShipment;
import pl.edu.pk.ztb.bagazomat.shipment.ShipmentService;
import pl.edu.pk.ztb.bagazomat.shipment.ShipmentStore;

import java.math.BigDecimal;
import java.time.Duration;
import java.time.Instant;
import java.util.UUID;

/** @author Anton Gorokh */
@Service
@Profile("dev")
class ShipmentSimulator {

	private static final int MAX_ATTEMPTS = 3;
	private static final UUID DEMO_SENDER = UUID.fromString("95912bb7-ca81-5398-b494-078466a4edd2");
	private static final Duration ORIGIN_DEPOSITED_AGO = Duration.ofDays(1).plusMinutes(1);
	private static final Duration ORIGIN_COLLECTED_AGO = Duration.ofDays(1);
	private static final Duration PICK_UP_WINDOW = Duration.ofDays(3);
	private static final AuditActor SIMULATOR = AuditActor.system("simulate-shipment");
	private static final AuditActor COURIER = AuditActor.system("simulate-courier");
	private static final String CREATED = "CREATED";
	private static final String PAID = "PAID";
	private static final String DEPOSITED = "DEPOSITED";
	private static final String COLLECTED = "COLLECTED";
	private static final String NO_PHONE = "Konto nie ma numeru telefonu, więc nie może odebrać przesyłki.";
	private static final String NO_FREE_CELL = "Brak wolnej skrytki na przesyłkę. Spróbuj ponownie później.";
	private static final String NO_TARIFF = "Brak aktualnej taryfy dla przesyłki.";
	private static final String NOTHING_TO_ADVANCE = "Przesyłka czeka na nadanie albo już dotarła do punktu odbioru.";

	private final DemoStore demoStore;
	private final ShipmentStore shipmentStore;
	private final CustomerDirectory customerDirectory;
	private final AccessCodeService accessCodeService;
	private final ShipmentService shipmentService;
	private final AuditWriter auditWriter;
	private final StoreErrors storeErrors;
	private final TransactionTemplate transactionTemplate;

	ShipmentSimulator(DemoStore demoStore, ShipmentStore shipmentStore, CustomerDirectory customerDirectory, AccessCodeService accessCodeService,
			ShipmentService shipmentService, AuditWriter auditWriter, StoreErrors storeErrors, TransactionTemplate transactionTemplate) {
		this.demoStore = demoStore;
		this.shipmentStore = shipmentStore;
		this.customerDirectory = customerDirectory;
		this.accessCodeService = accessCodeService;
		this.shipmentService = shipmentService;
		this.auditWriter = auditWriter;
		this.storeErrors = storeErrors;
		this.transactionTemplate = transactionTemplate;
	}

	IncomingShipment simulate(Jwt jwt) {
		String phone = phoneOf(jwt);
		long orderId = simulateWithRetry(jwt, phone);
		return shipmentService.findIncoming(jwt, orderId);
	}

	ShipmentStep advance(Jwt jwt, long orderId) {
		return transactionTemplate.execute(status -> moveCourier(jwt, orderId));
	}

	private ShipmentStep moveCourier(Jwt jwt, long orderId) {
		ShipmentLegs legs = demoStore.lockShipmentLegs(UUID.fromString(jwt.getSubject()), orderId)
				.orElseThrow(NotFoundException::new);
		if (legs.getOriginStatus() == LegStatus.OCCUPIED) {
			demoStore.collectOrigin(legs.getOriginId());
			writeStatusEvent(COURIER, AuditEntity.RESERVATION, legs.getOriginId(), COLLECTED, LegStatus.OCCUPIED, LegStatus.COMPLETED);
			return ShipmentStep.IN_TRANSIT;
		}
		if (legs.getOriginStatus() == LegStatus.COMPLETED && legs.getDestinationStatus() == LegStatus.BOOKED) {
			demoStore.depositDestination(legs.getDestinationId());
			accessCodeService.issueRecipientPickUpCode(legs.getDestinationId(), legs.getRecipientPhone());
			writeStatusEvent(COURIER, AuditEntity.RESERVATION, legs.getDestinationId(), DEPOSITED, LegStatus.BOOKED, LegStatus.OCCUPIED);
			return ShipmentStep.READY_FOR_PICK_UP;
		}
		throw new ConflictException(NOTHING_TO_ADVANCE);
	}

	private String phoneOf(Jwt jwt) {
		return customerDirectory.findPhone(UUID.fromString(jwt.getSubject()))
				.orElseThrow(() -> new ConflictException(NO_PHONE));
	}

	private long simulateWithRetry(Jwt jwt, String phone) {
		for (int attempt = 1; ; attempt++) {
			try {
				return transactionTemplate.execute(status -> fabricate(jwt, phone));
			} catch (DataIntegrityViolationException exception) {
				if (attempt == MAX_ATTEMPTS || !storeErrors.isBookingRace(exception)) {
					throw exception;
				}
			}
		}
	}

	private long fabricate(Jwt jwt, String phone) {
		Instant now = demoStore.now();
		FreeCell destination = pickDestination(now);
		long originCellId = pickOrigin(destination, now);
		long orderId = insertOrder(destination.getSize());
		shipmentStore.create(orderId, jwt.getClaimAsString("name"), phone, BigDecimal.ZERO);
		long originId = insertOrigin(orderId, originCellId, now);
		long destinationId = insertDestination(orderId, destination.getCellId(), now);
		accessCodeService.issueRecipientPickUpCode(destinationId, phone);
		writeHistory(orderId, originId, destinationId);
		return orderId;
	}

	private FreeCell pickDestination(Instant now) {
		return demoStore.findDestinationCell(now, now.plus(PICK_UP_WINDOW))
				.orElseThrow(() -> new ConflictException(NO_FREE_CELL));
	}

	private long pickOrigin(FreeCell destination, Instant now) {
		String size = destination.getSize().name();
		return demoStore.findOriginCell(destination.getLockermatId(), size, now.minus(ORIGIN_DEPOSITED_AGO), now.minus(ORIGIN_COLLECTED_AGO))
				.orElseThrow(() -> new ConflictException(NO_FREE_CELL));
	}

	private long insertOrder(CellSize size) {
		return demoStore.createPaidShipmentOrder(DEMO_SENDER, size)
				.orElseThrow(() -> new ConflictException(NO_TARIFF));
	}

	private long insertOrigin(long orderId, long cellId, Instant now) {
		return demoStore.addCollectedOrigin(orderId, cellId, now.minus(ORIGIN_DEPOSITED_AGO), now.minus(ORIGIN_COLLECTED_AGO));
	}

	private long insertDestination(long orderId, long cellId, Instant now) {
		return demoStore.addOccupiedDestination(orderId, cellId, now, now.plus(PICK_UP_WINDOW));
	}

	private void writeHistory(long orderId, long originId, long destinationId) {
		writeStatusEvent(SIMULATOR, AuditEntity.ORDER, orderId, CREATED, null, OrderStatus.AWAITING_PAYMENT);
		writeStatusEvent(SIMULATOR, AuditEntity.ORDER, orderId, PAID, OrderStatus.AWAITING_PAYMENT, OrderStatus.PAID);
		writeStatusEvent(SIMULATOR, AuditEntity.RESERVATION, originId, DEPOSITED, LegStatus.BOOKED, LegStatus.OCCUPIED);
		writeStatusEvent(SIMULATOR, AuditEntity.RESERVATION, originId, COLLECTED, LegStatus.OCCUPIED, LegStatus.COMPLETED);
		writeStatusEvent(SIMULATOR, AuditEntity.RESERVATION, destinationId, DEPOSITED, LegStatus.BOOKED, LegStatus.OCCUPIED);
	}

	private void writeStatusEvent(AuditActor actor, AuditEntity entityType, long entityId, String action, Enum<?> previous, Enum<?> next) {
		String previousName = previous == null ? null : previous.name();
		auditWriter.write(actor, entityType, entityId, action, new AuditChange("status_", previousName, next.name()));
	}
}
