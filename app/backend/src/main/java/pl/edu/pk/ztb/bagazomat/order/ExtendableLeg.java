package pl.edu.pk.ztb.bagazomat.order;

import java.math.BigDecimal;
import java.time.Instant;

/** @author Anton Gorokh */
public interface ExtendableLeg {

	Long getReservationId();

	Long getLockermatId();

	Instant getFrom();

	Instant getTo();

	BigDecimal getPricePerDay();
}
