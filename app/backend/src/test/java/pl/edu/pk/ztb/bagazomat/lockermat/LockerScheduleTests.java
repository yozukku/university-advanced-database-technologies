package pl.edu.pk.ztb.bagazomat.lockermat;

import org.junit.jupiter.api.Assertions;
import org.junit.jupiter.api.Test;

import java.time.Instant;
import java.time.ZoneId;
import java.util.List;

/** @author Anton Gorokh */
class LockerScheduleTests {

	private static final ZoneId WARSAW = ZoneId.of("Europe/Warsaw");

	@Test
	void treatsLockerWithoutHoursAsAlwaysOpen() {
		LockerSchedule schedule = new LockerSchedule(WARSAW, List.of());

		Assertions.assertTrue(schedule.isOpenAt(Instant.parse("2026-12-07T02:00:00Z")));
	}

	@Test
	void opensDaytimeIntervalInLockerTimeZone() {
		LockerSchedule schedule = new LockerSchedule(WARSAW, List.of(new OpeningHours(1, "09:00", "22:00")));

		Assertions.assertFalse(schedule.isOpenAt(Instant.parse("2026-12-07T07:59:00Z")));
		Assertions.assertTrue(schedule.isOpenAt(Instant.parse("2026-12-07T08:00:00Z")));
		Assertions.assertTrue(schedule.isOpenAt(Instant.parse("2026-12-07T20:59:00Z")));
		Assertions.assertFalse(schedule.isOpenAt(Instant.parse("2026-12-07T21:00:00Z")));
		Assertions.assertFalse(schedule.isOpenAt(Instant.parse("2026-12-08T10:00:00Z")));
	}

	@Test
	void keepsOvernightIntervalOnTheDayItStarts() {
		LockerSchedule schedule = new LockerSchedule(WARSAW, List.of(new OpeningHours(7, "20:00", "02:00")));

		Assertions.assertTrue(schedule.isOpenAt(Instant.parse("2026-12-06T19:30:00Z")));
		Assertions.assertTrue(schedule.isOpenAt(Instant.parse("2026-12-07T00:30:00Z")));
		Assertions.assertFalse(schedule.isOpenAt(Instant.parse("2026-12-07T01:00:00Z")));
		Assertions.assertFalse(schedule.isOpenAt(Instant.parse("2026-12-05T19:30:00Z")));
	}

	@Test
	void readsFullDayUntilMidnight() {
		LockerSchedule schedule = new LockerSchedule(WARSAW, List.of(new OpeningHours(1, "00:00", "24:00")));

		Assertions.assertTrue(schedule.isOpenAt(Instant.parse("2026-12-07T22:59:00Z")));
		Assertions.assertFalse(schedule.isOpenAt(Instant.parse("2026-12-07T23:00:00Z")));
	}
}
