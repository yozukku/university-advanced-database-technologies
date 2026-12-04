package pl.edu.pk.ztb.bagazomat.lockermat;

/** @author Anton Gorokh */
public record OpeningHours(int weekday, String opensAt, String closesAt) {

	int opensMinute() {
		return minuteOf(opensAt);
	}

	int closesMinute() {
		return minuteOf(closesAt);
	}

	private static int minuteOf(String time) {
		return Integer.parseInt(time.substring(0, 2)) * 60 + Integer.parseInt(time.substring(3, 5));
	}
}
