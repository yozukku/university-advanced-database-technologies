package pl.edu.pk.ztb.bagazomat.opening;

import pl.edu.pk.ztb.bagazomat.access.CodePurpose;
import pl.edu.pk.ztb.bagazomat.order.LegStatus;

import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface DoorJournal {

	boolean hasPendingOpening(long orderId);

	Optional<OpenableLeg> lockOrderOfOpenableLeg(UUID subject, long reservationId);

	LegStatus lockCell(long reservationId);

	Optional<Long> requestAppOpening(long reservationId, CodePurpose purpose, UUID subject);

	int markOpened(long id);

	int markAccessed(long id);

	void markDoorFailed(long id);
}
