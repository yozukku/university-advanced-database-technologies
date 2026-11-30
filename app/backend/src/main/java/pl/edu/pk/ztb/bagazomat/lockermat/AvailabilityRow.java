package pl.edu.pk.ztb.bagazomat.lockermat;

import java.math.BigDecimal;

/** @author Anton Gorokh */
public interface AvailabilityRow {

	Long getId();

	String getName();

	String getAddress();

	Double getLng();

	Double getLat();

	Long getDistance();

	CellSize getSize();

	Long getFree();

	BigDecimal getPrice();
}
