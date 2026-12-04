package pl.edu.pk.ztb.bagazomat;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.context.annotation.Import;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.annotation.Transactional;
import pl.edu.pk.ztb.bagazomat.access.CodePurpose;
import pl.edu.pk.ztb.bagazomat.audit.AuditEntity;
import pl.edu.pk.ztb.bagazomat.order.OrderType;
import pl.edu.pk.ztb.bagazomat.payment.PaymentKind;
import pl.edu.pk.ztb.bagazomat.postgres.AccessCode;
import pl.edu.pk.ztb.bagazomat.postgres.AuditEvent;
import pl.edu.pk.ztb.bagazomat.postgres.CellOpening;
import pl.edu.pk.ztb.bagazomat.postgres.Order;
import pl.edu.pk.ztb.bagazomat.postgres.Payment;
import pl.edu.pk.ztb.bagazomat.postgres.PgAccessCodeRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgAuditEventRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgCellOpeningRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgCustomerRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgLockermatCellRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgLockermatRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgOrderRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgPaymentRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgReservationRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgShipmentRepository;
import pl.edu.pk.ztb.bagazomat.postgres.PgTariffRepository;
import pl.edu.pk.ztb.bagazomat.postgres.Reservation;
import pl.edu.pk.ztb.bagazomat.postgres.Shipment;
import tools.jackson.databind.json.JsonMapper;

import java.math.BigDecimal;
import java.security.SecureRandom;
import java.time.Duration;
import java.time.Instant;
import java.util.List;

/** @author Anton Gorokh */
@SpringBootTest
@Import(PostgresContainerConfiguration.class)
class EntityMappingTests {

	@Autowired
	private JdbcTemplate jdbc;

	@Autowired
	private PgLockermatRepository lockermatRepository;

	@Autowired
	private PgLockermatCellRepository lockermatCellRepository;

	@Autowired
	private PgTariffRepository tariffRepository;

	@Autowired
	private PgCustomerRepository customerRepository;

	@Autowired
	private PgOrderRepository orderRepository;

	@Autowired
	private PgReservationRepository reservationRepository;

	@Autowired
	private PgShipmentRepository shipmentRepository;

	@Autowired
	private PgAccessCodeRepository accessCodeRepository;

	@Autowired
	private PgCellOpeningRepository cellOpeningRepository;

	@Autowired
	private PgPaymentRepository paymentRepository;

	@Autowired
	private PgAuditEventRepository auditEventRepository;

	@Test
	void readsSeedThroughReferenceEntities() {
		List<Integer> counts = List.of(lockermatRepository.findAll().size(), lockermatCellRepository.findAll().size(),
				tariffRepository.findAll().size(), customerRepository.findAll().size());

		Assertions.assertEquals(List.of(12, 144, 3, 3), counts);
	}

	@Test
	@Transactional
	void insertsOneRowPerSequenceBackedEntity() {
		Instant from = Instant.now().plus(Duration.ofHours(1));
		Instant to = from.plus(Duration.ofHours(4));

		Order order = orderRepository.saveAndFlush(TestRows.order(jdbc, "TEST-MAP-1", OrderType.STORAGE));
		assertInserted("order_", orderRepository, order.getId());

		Reservation reservation = reservationRepository.saveAndFlush(TestRows.storageLeg(jdbc, order, from, to));
		assertInserted("reservation_", reservationRepository, reservation.getId());

		Order shipmentOrder = orderRepository.saveAndFlush(TestRows.order(jdbc, "TEST-MAP-2", OrderType.SHIPMENT));
		Shipment shipment = shipmentRepository.saveAndFlush(new Shipment(shipmentOrder.getId(), "Jan Nowak", "+48500100300", new BigDecimal("100.00")));
		assertInserted("shipment_", shipmentRepository, shipment.getId());

		AccessCode accessCode = accessCodeRepository.saveAndFlush(
				new AccessCode(accessCodeRepository.nextId(), reservation.getId(), CodePurpose.DROP_OFF, randomDigest(), from, to));
		assertInserted("access_code_", accessCodeRepository, accessCode.getId());

		CellOpening opening = cellOpeningRepository.saveAndFlush(new CellOpening(accessCode.getId(), CellOpening.Channel.APP, TestRows.ANNA));
		assertInserted("cell_opening_", cellOpeningRepository, opening.getId());

		Payment payment = paymentRepository.saveAndFlush(new Payment(order.getId(), PaymentKind.CHARGE, new BigDecimal("15.00"), "MOCK"));
		assertInserted("payment_", paymentRepository, payment.getId());

		AuditEvent event = auditEventRepository.saveAndFlush(new AuditEvent(AuditEntity.ORDER, order.getId(), "CREATED",
				JsonMapper.shared().readTree("{\"kind\": \"SYSTEM\", \"job\": \"test\"}"), JsonMapper.shared().readTree("[]")));
		assertInserted("audit_event_", auditEventRepository, event.getId());
	}

	private void assertInserted(String table, JpaRepository<?, Long> repository, Long id) {
		Assertions.assertTrue(repository.existsById(id), table);
		Assertions.assertEquals(id, jdbc.queryForObject("select currval(?::regclass)", Long.class, table + "id_seq_"), table);
	}

	private byte[] randomDigest() {
		byte[] digest = new byte[32];
		new SecureRandom().nextBytes(digest);
		return digest;
	}
}
