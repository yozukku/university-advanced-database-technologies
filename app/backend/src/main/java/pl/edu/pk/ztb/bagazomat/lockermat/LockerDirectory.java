package pl.edu.pk.ztb.bagazomat.lockermat;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

/** @author Anton Gorokh */
public interface LockerDirectory {

	List<AvailabilityRow> findAvailability(String pattern, Instant from, Instant to);

	Optional<Long> findFreeCell(long lockermatId, String size, Instant from, Instant to);
}
