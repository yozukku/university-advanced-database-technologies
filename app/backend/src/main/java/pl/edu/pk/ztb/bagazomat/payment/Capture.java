package pl.edu.pk.ztb.bagazomat.payment;

import java.math.BigDecimal;

/** @author Anton Gorokh */
public interface Capture {

	Long getId();

	BigDecimal getAmount();
}
