package pl.edu.pk.ztb.bagazomat.lockermat;

import org.springframework.stereotype.Service;
import pl.edu.pk.ztb.bagazomat.api.InvalidRequestException;
import pl.edu.pk.ztb.bagazomat.lockermat.LockermatAvailability.SizeAvailability;

import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** @author Anton Gorokh */
@Service
class LockermatService {

	private final LockerDirectory lockerDirectory;
	private final LockerSchedules lockerSchedules;

	LockermatService(LockerDirectory lockerDirectory, LockerSchedules lockerSchedules) {
		this.lockerDirectory = lockerDirectory;
		this.lockerSchedules = lockerSchedules;
	}

	List<LockermatAvailability> findAvailable(String query, Instant from, Instant to, Double lat, Double lng) {
		if (!from.isBefore(to) || (lat == null) != (lng == null)) {
			throw new InvalidRequestException();
		}
		GeoPoint near = lat == null ? null : new GeoPoint(lat, lng);
		List<AvailabilityRow> rows = lockerDirectory.findAvailability(toPattern(query), from, to, near);
		return groupByLockermat(rows, lockerSchedules.all(), from, to);
	}

	List<TariffRow> findTariffs() {
		return lockerDirectory.findCurrentTariffs();
	}

	private String toPattern(String query) {
		String literal = query.strip()
				.replace("\\", "\\\\")
				.replace("%", "\\%")
				.replace("_", "\\_");
		return "%" + literal + "%";
	}

	private List<LockermatAvailability> groupByLockermat(List<AvailabilityRow> rows, Map<Long, LockerSchedule> schedules, Instant from, Instant to) {
		return rows.stream()
				.collect(Collectors.groupingBy(AvailabilityRow::getId, LinkedHashMap::new, Collectors.toList()))
				.values()
				.stream()
				.map(sizeRows -> toLockermatAvailability(sizeRows, schedules.get(sizeRows.getFirst().getId()), from, to))
				.toList();
	}

	private LockermatAvailability toLockermatAvailability(List<AvailabilityRow> sizeRows, LockerSchedule schedule, Instant from, Instant to) {
		AvailabilityRow lockermat = sizeRows.getFirst();
		List<SizeAvailability> sizes = sizeRows.stream()
				.map(row -> new SizeAvailability(row.getSize(), row.getFree(), row.getPrice()))
				.toList();
		return new LockermatAvailability(lockermat.getId(), lockermat.getName(), lockermat.getAddress(), lockermat.getLng(), lockermat.getLat(),
				lockermat.getDistance(), schedule.hours(), schedule.isOpenAt(from), schedule.isOpenAt(LockerSchedule.lastMinuteOf(to)), sizes);
	}
}
