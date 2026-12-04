package pl.edu.pk.ztb.bagazomat.shipment;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.order.LegStatus;

import java.time.Instant;

/** @author Anton Gorokh */
public interface IncomingShipment {

	Long getOrderId();

	Long getReservationId();

	String getNumber();

	CellSize getSize();

	Long getOriginLockermatId();

	String getOriginName();

	LegStatus getStatus();

	Long getLockermatId();

	String getLockermatName();

	String getLockermatAddress();

	Short getCellNumber();

	Instant getFrom();

	Instant getTo();

	Instant getDepositedAt();

	Instant getCollectedAt();
}
