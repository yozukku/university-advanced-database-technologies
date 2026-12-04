package pl.edu.pk.ztb.bagazomat.demo;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;

import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface DemoStore {

	void reset();

	Instant now();

	Optional<FreeCell> findDestinationCell(Instant from, Instant to);

	Optional<Long> findOriginCell(long destinationLockermatId, String size, Instant depositedAt, Instant collectedAt);

	Optional<Long> createPaidShipmentOrder(UUID sender, CellSize size);

	long addCollectedOrigin(long orderId, long cellId, Instant depositedAt, Instant collectedAt);

	long addOccupiedDestination(long orderId, long cellId, Instant from, Instant to);

	Optional<ShipmentLegs> lockShipmentLegs(UUID sender, long orderId);

	void collectOrigin(long reservationId);

	void depositDestination(long reservationId);
}
