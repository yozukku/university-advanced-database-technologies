package pl.edu.pk.ztb.bagazomat.lockermat;

import java.math.BigDecimal;

/** @author Anton Gorokh */
public interface TariffRow {

	CellSize getSize();

	BigDecimal getStoragePricePerDay();

	BigDecimal getShipmentPrice();

	BigDecimal getOverstayPricePerDay();
}
