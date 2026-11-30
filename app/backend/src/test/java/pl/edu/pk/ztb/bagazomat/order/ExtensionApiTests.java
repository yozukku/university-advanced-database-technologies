package pl.edu.pk.ztb.bagazomat.order;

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
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;
import org.springframework.test.web.servlet.request.MockMvcRequestBuilders;
import org.springframework.test.web.servlet.result.MockMvcResultMatchers;
import pl.edu.pk.ztb.bagazomat.PostgresContainerConfiguration;
import pl.edu.pk.ztb.bagazomat.TestRows;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

import java.nio.charset.StandardCharsets;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.List;
import java.util.Map;

/** @author Anton Gorokh */
@SpringBootTest
@AutoConfigureMockMvc
@Import(PostgresContainerConfiguration.class)
class ExtensionApiTests {

	private static final String ANNA = TestRows.ANNA.toString();
	private static final String JAN = "a4bba234-ddf1-5dbc-bf7d-fca171bfe08f";
	private static final String LOCKERMAT = "KRK-GLOWNY";
	private static final JsonMapper JSON = JsonMapper.builder().build();
	private static final String TRUNCATE_ORDERS = """
			truncate order_, reservation_, shipment_, payment_, access_code_, incident_, cell_opening_, audit_event_
			""";

	private final Instant from = Instant.now().plus(Duration.ofHours(1)).truncatedTo(ChronoUnit.SECONDS);
	private final Instant to = from.plus(Duration.ofHours(4));

	@Autowired
	private MockMvc mockMvc;

	@Autowired
	private JdbcTemplate jdbc;

	@AfterEach
	void removeOrders() {
		jdbc.execute(TRUNCATE_ORDERS);
	}

	@Test
	void offersThreeDailyExtensionsPricedByTariff() throws Exception {
		long orderId = bookAndPay(ANNA, from, to);

		JsonNode options = getOk(ANNA, "/api/orders/" + orderId + "/extensions");

		Assertions.assertEquals(3, options.size());
		Assertions.assertEquals(List.of(15.0, 30.0, 45.0), options.valueStream().map(option -> option.path("price").asDouble()).toList());
		Assertions.assertTrue(options.valueStream().allMatch(option -> option.path("available").asBoolean()));
		Assertions.assertEquals(to.plus(Duration.ofDays(2)), Instant.parse(options.path(1).path("to").asString()));
	}

	@Test
	void movesLegAndCodesAfterPaidExtension() throws Exception {
		long orderId = bookAndPay(ANNA, from, to);

		JsonNode extension = extend(ANNA, orderId, 2, "SUCCESS", HttpStatus.CREATED);

		Instant extended = to.plus(Duration.ofDays(2));
		Assertions.assertEquals("COMPLETED", extension.path("status").asString());
		Assertions.assertEquals(extended, Instant.parse(extension.path("to").asString()));
		Assertions.assertEquals(extended, Instant.parse(getOk(ANNA, "/api/orders/" + orderId).path("to").asString()));
		Assertions.assertEquals(List.of(extended, extended), jdbc.queryForList("select valid_to_ from access_code_ where status_ = 'ACTIVE' order by id_",
				Timestamp.class).stream().map(Timestamp::toInstant).toList());
		Assertions.assertEquals(45.0, getOk(ANNA, "/api/orders/" + orderId).path("paid").asDouble());
		Assertions.assertEquals(1, jdbc.queryForObject("""
				select count(*) from audit_event_
				where entity_ = 'RESERVATION' and action_ = 'EXTENDED' and changes_ -> 0 ->> 'f' = 'to_'
				""", Integer.class));
	}

	@Test
	void keepsLegAfterDeclinedPayment() throws Exception {
		long orderId = bookAndPay(ANNA, from, to);

		JsonNode extension = extend(ANNA, orderId, 1, "FAILURE", HttpStatus.CREATED);

		Assertions.assertEquals("FAILED", extension.path("status").asString());
		Assertions.assertEquals(to, Instant.parse(getOk(ANNA, "/api/orders/" + orderId).path("to").asString()));
		Assertions.assertEquals(List.of("CHARGE:COMPLETED", "EXTENSION:FAILED"),
				jdbc.queryForList("select kind_ || ':' || status_ from payment_ order by id_", String.class));
	}

	@Test
	void rejectsExtensionOverNextBookingOfTheCell() throws Exception {
		long orderId = bookAndPay(ANNA, from, to);
		bookAndPay(JAN, to.plus(Duration.ofHours(2)), to.plus(Duration.ofHours(6)));

		JsonNode options = getOk(ANNA, "/api/orders/" + orderId + "/extensions");
		extend(ANNA, orderId, 1, "SUCCESS", HttpStatus.CONFLICT);

		Assertions.assertFalse(options.path(0).path("available").asBoolean());
		Assertions.assertFalse(options.path(0).path("reason").asString().isBlank());
		Assertions.assertEquals(List.of("CHARGE:COMPLETED", "CHARGE:COMPLETED"),
				jdbc.queryForList("select kind_ || ':' || status_ from payment_ order by id_", String.class));
	}

	@Test
	void refundsExtensionWithChargeOnCancellation() throws Exception {
		long orderId = bookAndPay(ANNA, from, to);
		extend(ANNA, orderId, 1, "SUCCESS", HttpStatus.CREATED);

		JsonNode cancelled = JSON.readTree(perform(post(ANNA, "/api/orders/" + orderId + "/cancel"), HttpStatus.OK));

		Assertions.assertEquals(30.0, cancelled.path("refund").asDouble());
	}

	@Test
	void hidesOrderOfOtherCustomerAndRejectsBadDays() throws Exception {
		long orderId = bookAndPay(ANNA, from, to);

		perform(as(JAN, MockMvcRequestBuilders.get("/api/orders/" + orderId + "/extensions")), HttpStatus.NOT_FOUND);
		extend(JAN, orderId, 1, "SUCCESS", HttpStatus.NOT_FOUND);
		extend(ANNA, orderId, 4, "SUCCESS", HttpStatus.BAD_REQUEST);
	}

	private JsonNode extend(String subject, long orderId, int days, String result, HttpStatus status) throws Exception {
		MockHttpServletRequestBuilder request = post(subject, "/api/orders/" + orderId + "/extensions")
				.contentType(MediaType.APPLICATION_JSON)
				.content(JSON.writeValueAsString(Map.of("days", days, "result", result)));
		return JSON.readTree(perform(request, status));
	}

	private long bookAndPay(String subject, Instant windowFrom, Instant windowTo) throws Exception {
		Map<String, Object> order = Map.of("lockermatId", lockermatId(), "size", "S", "from", windowFrom.toString(), "to", windowTo.toString());
		MockHttpServletRequestBuilder book = post(subject, "/api/orders")
				.contentType(MediaType.APPLICATION_JSON)
				.content(JSON.writeValueAsString(order));
		long orderId = JSON.readTree(perform(book, HttpStatus.CREATED)).path("id").asLong();
		MockHttpServletRequestBuilder pay = post(subject, "/api/orders/" + orderId + "/payments")
				.contentType(MediaType.APPLICATION_JSON)
				.content(JSON.writeValueAsString(Map.of("result", "SUCCESS")));
		perform(pay, HttpStatus.CREATED);
		return orderId;
	}

	private JsonNode getOk(String subject, String path) throws Exception {
		return JSON.readTree(perform(as(subject, MockMvcRequestBuilders.get(path)), HttpStatus.OK));
	}

	private MockHttpServletRequestBuilder post(String subject, String path) {
		return as(subject, MockMvcRequestBuilders.post(path)).with(SecurityMockMvcRequestPostProcessors.csrf());
	}

	private MockHttpServletRequestBuilder as(String subject, MockHttpServletRequestBuilder request) {
		String email = subject.equals(ANNA) ? "anna@example.test" : "jan@example.test";
		return request.with(SecurityMockMvcRequestPostProcessors.jwt().jwt(jwt -> jwt.subject(subject).claim("email", email)));
	}

	private String perform(MockHttpServletRequestBuilder request, HttpStatus status) throws Exception {
		return mockMvc.perform(request)
				.andExpect(MockMvcResultMatchers.status().is(status.value()))
				.andReturn()
				.getResponse()
				.getContentAsString(StandardCharsets.UTF_8);
	}

	private long lockermatId() {
		return jdbc.queryForObject("select id_ from lockermat_ where code_ = ?", Long.class, LOCKERMAT);
	}
}
