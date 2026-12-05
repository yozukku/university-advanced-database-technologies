package pl.edu.pk.ztb.bagazomat.api;

/** @author Anton Gorokh */
public interface StoreErrors {

	boolean isBookingRace(Throwable exception);

	boolean isCodeCollision(Throwable exception);

	boolean isConflict(Throwable exception);
}
