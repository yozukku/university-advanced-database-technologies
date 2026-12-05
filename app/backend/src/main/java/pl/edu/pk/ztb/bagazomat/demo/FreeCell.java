package pl.edu.pk.ztb.bagazomat.demo;

import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;

/** @author Anton Gorokh */
public interface FreeCell {

	Long getCellId();

	Long getLockermatId();

	CellSize getSize();
}
