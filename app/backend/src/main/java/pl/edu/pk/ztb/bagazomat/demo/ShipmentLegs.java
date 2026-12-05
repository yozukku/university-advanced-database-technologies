package pl.edu.pk.ztb.bagazomat.demo;

import pl.edu.pk.ztb.bagazomat.order.LegStatus;

/** @author Anton Gorokh */
public interface ShipmentLegs {

	Long getOriginId();

	LegStatus getOriginStatus();

	Long getDestinationId();

	LegStatus getDestinationStatus();

	String getRecipientPhone();
}
