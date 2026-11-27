package pl.edu.pk.ztb.bagazomat.lockermat;

import org.springframework.stereotype.Service;

import java.time.ZoneId;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.stream.Collectors;

/** @author Anton Gorokh */
@Service
public class LockerSchedules {

	private final LockerDirectory lockerDirectory;

	public LockerSchedules(LockerDirectory lockerDirectory) {
		this.lockerDirectory = lockerDirectory;
	}

	public LockerSchedule of(long lockermatId) {
		return toSchedule(lockerDirectory.findSchedule(lockermatId));
	}

	Map<Long, LockerSchedule> all() {
		return lockerDirectory.findSchedules().stream()
				.collect(Collectors.groupingBy(ScheduleRow::getLockermatId, LinkedHashMap::new, Collectors.collectingAndThen(Collectors.toList(), this::toSchedule)));
	}

	private LockerSchedule toSchedule(List<ScheduleRow> rows) {
		if (rows.isEmpty()) {
			return new LockerSchedule(ZoneId.of("Europe/Warsaw"), List.of());
		}
		List<OpeningHours> hours = rows.stream()
				.filter(row -> Objects.nonNull(row.getWeekday()))
				.map(row -> new OpeningHours(row.getWeekday(), row.getOpensAt(), row.getClosesAt()))
				.toList();
		return new LockerSchedule(ZoneId.of(rows.getFirst().getTimeZone()), hours);
	}
}
