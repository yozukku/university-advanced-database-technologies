package pl.edu.pk.ztb.bagazomat.shipment;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.order.LegStatus;
import pl.edu.pk.ztb.bagazomat.order.OrderStatus;

import java.math.BigDecimal;
import java.time.Instant;

/** @author Anton Gorokh */
public interface OutgoingShipment {

	Long getOrderId();

	String getNumber();

	OrderStatus getStatus();

	CellSize getSize();

	BigDecimal getPrice();

	Instant getPaymentDeadline();

	Instant getCreatedAt();

	Instant getPaidAt();

	Instant getClosedAt();

	String getRecipientName();

	String getRecipientPhone();

	Long getOriginReservationId();

	LegStatus getOriginStatus();

	Long getOriginLockermatId();

	String getOriginName();

	String getOriginAddress();

	Short getOriginCellNumber();

	Instant getDropOffBy();

	Instant getPostedAt();

	Instant getTransitAt();

	Long getDestinationLockermatId();

	String getDestinationName();

	String getDestinationAddress();

	Instant getPickUpBy();

	Instant getReadyAt();

	Instant getPickedAt();
}
