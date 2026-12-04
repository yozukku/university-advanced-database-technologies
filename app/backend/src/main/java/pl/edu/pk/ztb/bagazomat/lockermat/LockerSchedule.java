package pl.edu.pk.ztb.bagazomat.lockermat;

import java.time.Duration;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.List;

/** @author Anton Gorokh */
public record LockerSchedule(ZoneId zone, List<OpeningHours> hours) {

	private static final int DAYS_IN_WEEK = 7;

	public static Instant lastMinuteOf(Instant end) {
		return end.minus(Duration.ofMinutes(1));
	}

	public boolean isOpenAt(Instant at) {
		if (hours.isEmpty()) {
			return true;
		}
		ZonedDateTime local = at.atZone(zone);
		int weekday = local.getDayOfWeek().getValue();
		int minute = local.getHour() * 60 + local.getMinute();
		return hours.stream().anyMatch(interval -> covers(interval, weekday, minute));
	}

	private boolean covers(OpeningHours interval, int weekday, int minute) {
		int opens = interval.opensMinute();
		int closes = interval.closesMinute();
		if (opens < closes) {
			return interval.weekday() == weekday && minute >= opens && minute < closes;
		}
		int previousDay = weekday == 1 ? DAYS_IN_WEEK : weekday - 1;
		return (interval.weekday() == weekday && minute >= opens) || (interval.weekday() == previousDay && minute < closes);
	}
}
