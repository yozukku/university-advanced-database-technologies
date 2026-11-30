package pl.edu.pk.ztb.bagazomat.shipment;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface ShipmentStore {

	void create(long orderId, String recipientName, String recipientPhone, BigDecimal declaredValue);

	List<IncomingShipment> findIncoming(UUID subject);

	Optional<IncomingShipment> findIncoming(UUID subject, long orderId);

	List<OutgoingShipment> findOutgoing(UUID subject);

	Optional<OutgoingShipment> findOutgoing(UUID subject, long orderId);
}
