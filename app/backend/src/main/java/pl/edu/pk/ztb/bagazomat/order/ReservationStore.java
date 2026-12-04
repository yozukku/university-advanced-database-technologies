package pl.edu.pk.ztb.bagazomat.order;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;

import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface ReservationStore {

	long book(long orderId, CellSize size, long cellId, Leg leg, Instant from, Instant to);

	void cancelBookedLegs(long orderId);

	Optional<LegWindow> findBookedLeg(long orderId, Leg leg);

	Optional<LegWindow> findLeg(long reservationId);

	Optional<ExtendableLeg> findExtendableLeg(UUID subject, long orderId);

	boolean overlapsOtherLeg(long reservationId, Instant from, Instant to);

	void moveEnd(long reservationId, Instant to);
}
