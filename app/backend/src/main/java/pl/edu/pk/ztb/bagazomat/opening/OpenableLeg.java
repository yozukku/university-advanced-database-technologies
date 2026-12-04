package pl.edu.pk.ztb.bagazomat.opening;

import pl.edu.pk.ztb.bagazomat.order.Leg;

/** @author Anton Gorokh */
public interface OpenableLeg {

	Long getOrderId();

	Leg getLeg();

	String getRecipientPhone();
}
