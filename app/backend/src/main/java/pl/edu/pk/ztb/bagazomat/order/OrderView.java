package pl.edu.pk.ztb.bagazomat.order;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;

import java.math.BigDecimal;
import java.time.Instant;

/** @author Anton Gorokh */
public interface OrderView {

	Long getId();

	String getNumber();

	OrderStatus getStatus();

	CellSize getSize();

	BigDecimal getPrice();

	BigDecimal getPaid();

	Instant getPaidAt();

	Instant getPaymentDeadline();

	Instant getCreatedAt();

	Instant getClosedAt();

	Long getReservationId();

	LegStatus getReservationStatus();

	Instant getFrom();

	Instant getTo();

	Instant getDepositedAt();

	Instant getCollectedAt();

	Long getLockermatId();

	String getLockermatName();

	String getLockermatAddress();

	Short getCellNumber();
}
