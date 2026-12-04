package pl.edu.pk.ztb.bagazomat.order;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;

import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface OrderStore {

	Optional<Long> createStorageOrder(UUID subject, CellSize size, Instant from, Instant to);

	Optional<Long> createShipmentOrder(UUID subject, CellSize size);

	List<OrderView> findStorageOrders(UUID subject);

	Optional<OrderView> findStorageOrder(UUID subject, long id);

	boolean isOwnerOrRecipient(UUID subject, long id);

	boolean isOwner(UUID subject, long id);

	List<OrderEvent> findHistory(long id);

	Optional<OrderStatus> lockStorageOrder(UUID subject, long id);

	Optional<OwnOrder> lockOwnOrder(UUID subject, long id);

	Optional<Long> lockOrder(long id);

	void markPaid(long id);

	int markCancelled(long id);

	void markCompleted(long id);

	List<Long> findOverdueOrderIds();

	int markExpired(long id);
}
