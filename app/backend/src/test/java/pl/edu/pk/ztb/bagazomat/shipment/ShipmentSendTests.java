package pl.edu.pk.ztb.bagazomat.shipment;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders;
import pl.edu.pk.ztb.bagazomat.PostgresContainerConfiguration;
import pl.edu.pk.ztb.bagazomat.TestRows;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** @author Anton Gorokh */
@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("dev")
@Import(PostgresContainerConfiguration.class)
class ShipmentSendTests {

	private static final String ANNA = TestRows.ANNA.toString();
	private static final String JAN = "a4bba234-ddf1-5dbc-bf7d-fca171bfe08f";
	private static final String JAN_PHONE = "+48500100300";
	private static final Map<String, List<String>> USERS = Map.of(
			ANNA, List.of("anna@example.test", "Anna Kowalska"),
			JAN, List.of("jan@example.test", "Jan Nowak"));

	private static final JsonMapper JSON = JsonMapper.builder().build();

	private static final String TRUNCATE_ORDERS = """
			truncate order_, reservation_, shipment_, payment_, access_code_, incident_, cell_opening_, audit_event_
			""";

	private static final String LEGS = """
			select r.leg_ || ':' || r.status_ || ':' || l.code_
			from reservation_ r
			         join lockermat_cell_ c on c.id_ = r.cell_id_
			         join lockermat_ l on l.id_ = c.lockermat_id_
			where r.order_id_ = ?
			order by r.id_
			""";

	private static final String CODES = """
			select r.leg_ || ':' || a.purpose_ || ':' || a.status_ || ':' || coalesce(a.sent_to_phone_, '-')
			from access_code_ a
			         join reservation_ r on r.id_ = a.reservation_id_
			where r.order_id_ = ?
			order by a.id_
			""";

	@Autowired
	private MockMvc mockMvc;

	@Autowired
	private JdbcTemplate jdbc;

	@AfterEach
	void removeOrders() {
		jdbc.execute(TRUNCATE_ORDERS);
	}

	@Test
	void deliversParcelFromSenderToRecipient() throws Exception {
		JsonNode created = send(ANNA, shipment("KRK-GLOWNY", "WAW-PKIN", " Jan   Nowak ", "+48 500 100 300"));
		long orderId = created.path("orderId").asLong();
		long originId = created.path("originReservationId").asLong();

		Assertions.assertEquals("AWAITING_PAYMENT", created.path("status").asString());
		Assertions.assertEquals("Jan Nowak|" + JAN_PHONE, created.path("recipientName").asString() + "|" + created.path("recipientPhone").asString());
		Assertions.assertEquals(List.of("ORIGIN:BOOKED:KRK-GLOWNY", "DESTINATION:BOOKED:WAW-PKIN"), jdbc.queryForList(LEGS, String.class, orderId));
		Assertions.assertEquals(List.of(created), list(ANNA, "/api/shipments/outgoing"));

		pay(ANNA, orderId);
		Assertions.assertEquals(List.of("ORIGIN:DROP_OFF:ACTIVE:-"), jdbc.queryForList(CODES, String.class, orderId));
		advance(ANNA, orderId, HttpStatus.CONFLICT);

		Assertions.assertEquals("DROP_OFF", open(ANNA, originId, HttpStatus.OK).path("purpose").asString());
		open(ANNA, originId, HttpStatus.CONFLICT);
		Assertions.assertEquals(List.of(), list(JAN, "/api/shipments/incoming"));

		Assertions.assertEquals("IN_TRANSIT", advance(ANNA, orderId, HttpStatus.OK).asString());
		Assertions.assertEquals("READY_FOR_PICK_UP", advance(ANNA, orderId, HttpStatus.OK).asString());
		advance(ANNA, orderId, HttpStatus.CONFLICT);
		advance(JAN, orderId, HttpStatus.NOT_FOUND);
		Assertions.assertEquals(List.of("ORIGIN:COMPLETED:KRK-GLOWNY", "DESTINATION:OCCUPIED:WAW-PKIN"), jdbc.queryForList(LEGS, String.class, orderId));
		Assertions.assertEquals(List.of("ORIGIN:DROP_OFF:USED:-", "DESTINATION:PICK_UP:ACTIVE:" + JAN_PHONE), jdbc.queryForList(CODES, String.class, orderId));

		List<JsonNode> incoming = list(JAN, "/api/shipments/incoming");
		Assertions.assertEquals(1, incoming.size());
		Assertions.assertEquals(orderId, incoming.getFirst().path("orderId").asLong());
		Assertions.assertEquals(jdbc.queryForObject("select name_ from lockermat_ where code_ = 'KRK-GLOWNY'", String.class),
				incoming.getFirst().path("originName").asString());
		Assertions.assertEquals(lockermatId("WAW-PKIN"), incoming.getFirst().path("lockermatId").asLong());
		Assertions.assertEquals(lockermatId("KRK-GLOWNY"), incoming.getFirst().path("originLockermatId").asLong());
		long destinationId = incoming.getFirst().path("reservationId").asLong();
		open(ANNA, destinationId, HttpStatus.NOT_FOUND);
		Assertions.assertEquals(List.of(), list(ANNA, "/api/shipments/incoming/" + orderId + "/codes"));
		Assertions.assertEquals(List.of(), list(ANNA, "/api/orders/" + orderId + "/codes"));
		List<JsonNode> codes = list(JAN, "/api/shipments/incoming/" + orderId + "/codes");
		Assertions.assertEquals(List.of("PICK_UP"), codes.stream().map(code -> code.path("purpose").asString()).toList());
		Assertions.assertEquals(6, codes.getFirst().path("pin").asString().length());

		Assertions.assertEquals("PICK_UP", open(JAN, destinationId, HttpStatus.OK).path("purpose").asString());
		JsonNode delivered = list(ANNA, "/api/shipments/outgoing").getFirst();
		Assertions.assertEquals("COMPLETED", delivered.path("status").asString());
		Assertions.assertFalse(delivered.path("pickedAt").isNull());
		Assertions.assertEquals(List.of("ORDER:CREATED", "ORDER:PAID", "RESERVATION:DEPOSITED", "RESERVATION:COLLECTED", "RESERVATION:DEPOSITED",
				"RESERVATION:COLLECTED"), jdbc.queryForList("select entity_ || ':' || action_ from audit_event_ where entity_ in ('ORDER', 'RESERVATION') order by id_", String.class));
	}

	@Test
	void refundsParcelCancelledBeforePosting() throws Exception {
		long orderId = send(ANNA, shipment("KRK-GLOWNY", "WAW-PKIN", "Jan Nowak", JAN_PHONE)).path("orderId").asLong();
		pay(ANNA, orderId);

		JsonNode cancelled = JSON.readTree(perform(post(ANNA, "/api/orders/" + orderId + "/cancel"), HttpStatus.OK));

		Assertions.assertEquals("CANCELLED", cancelled.path("status").asString());
		Assertions.assertTrue(cancelled.path("refund").asDouble() > 0);
		Assertions.assertEquals(List.of("ORIGIN:CANCELLED:KRK-GLOWNY", "DESTINATION:CANCELLED:WAW-PKIN"), jdbc.queryForList(LEGS, String.class, orderId));
		Assertions.assertEquals(List.of("ORIGIN:DROP_OFF:REVOKED:-"), jdbc.queryForList(CODES, String.class, orderId));
	}

	@Test
	void rejectsInvalidParcel() throws Exception {
		perform(sendRequest(ANNA, shipment("KRK-GLOWNY", "KRK-GLOWNY", "Jan Nowak", JAN_PHONE)), HttpStatus.BAD_REQUEST);
		perform(sendRequest(ANNA, shipment("KRK-GLOWNY", "WAW-PKIN", "Jan Nowak", "+49500100300")), HttpStatus.BAD_REQUEST);
		perform(sendRequest(ANNA, shipment("KRK-GLOWNY", "WAW-PKIN", "Jan Nowak", "500100300")), HttpStatus.BAD_REQUEST);
		perform(sendRequest(ANNA, shipment("KRK-GLOWNY", "WAW-PKIN", " ", JAN_PHONE)), HttpStatus.BAD_REQUEST);
		Assertions.assertEquals(0, jdbc.queryForObject("select count(*) from order_", Integer.class));
	}

	private Map<String, Object> shipment(String origin, String destination, String name, String phone) {
		Map<String, Object> body = new HashMap<>();
		body.put("originLockermatId", lockermatId(origin));
		body.put("destinationLockermatId", lockermatId(destination));
		body.put("size", "S");
		body.put("recipientName", name);
		body.put("recipientPhone", phone);
		return body;
	}

	private JsonNode send(String subject, Map<String, Object> body) throws Exception {
		return JSON.readTree(perform(sendRequest(subject, body), HttpStatus.CREATED));
	}

	private MockHttpServletRequestBuilder sendRequest(String subject, Map<String, Object> body) {
		return post(subject, "/api/shipments")
				.contentType(MediaType.APPLICATION_JSON)
				.content(JSON.writeValueAsString(body));
	}

	private void pay(String subject, long orderId) throws Exception {
		MockHttpServletRequestBuilder request = post(subject, "/api/orders/" + orderId + "/payments")
				.contentType(MediaType.APPLICATION_JSON)
				.content(JSON.writeValueAsString(Map.of("result", "SUCCESS")));
		perform(request, HttpStatus.CREATED);
	}

	private JsonNode open(String subject, long reservationId, HttpStatus status) throws Exception {
		return JSON.readTree(perform(post(subject, "/api/reservations/" + reservationId + "/open"), status));
	}

	private JsonNode advance(String subject, long orderId, HttpStatus status) throws Exception {
		return JSON.readTree(perform(post(subject, "/api/dev/shipments/" + orderId + "/advance"), status));
	}

	private List<JsonNode> list(String subject, String path) throws Exception {
		List<JsonNode> items = new ArrayList<>();
		JSON.readTree(perform(as(subject, MockMvcRequestBuilders.get(path)), HttpStatus.OK)).forEach(items::add);
		return items;
	}

	private MockHttpServletRequestBuilder post(String subject, String path) {
		return as(subject, MockMvcRequestBuilders.post(path)).with(SecurityMockMvcRequestPostProcessors.csrf());
	}

	private MockHttpServletRequestBuilder as(String subject, MockHttpServletRequestBuilder request) {
		List<String> user = USERS.get(subject);
		return request.with(SecurityMockMvcRequestPostProcessors.jwt().jwt(jwt -> jwt.subject(subject).claim("email", user.get(0)).claim("name", user.get(1))));
	}

	private String perform(MockHttpServletRequestBuilder request, HttpStatus status) throws Exception {
		MvcResult result = mockMvc.perform(request).andReturn();
		String body = result.getResponse().getContentAsString(StandardCharsets.UTF_8);
		Assertions.assertEquals(status.value(), result.getResponse().getStatus(), body);
		return body;
	}

	private long lockermatId(String code) {
		return jdbc.queryForObject("select id_ from lockermat_ where code_ = ?", Long.class, code);
	}
}
