package pl.edu.pk.ztb.bagazomat.access;

import java.time.Instant;
import java.util.List;
import java.util.UUID;
import java.util.function.LongFunction;

/** @author Anton Gorokh */
public interface AccessCodeStore {

	long issue(long reservationId, CodePurpose purpose, String sentToPhone, Instant validFrom, Instant validTo, LongFunction<byte[]> codeHmacOf);

	List<ActiveCode> findActiveByOrderId(long orderId);

	List<ActiveCode> findActiveForRecipient(UUID subject, long orderId);

	void revokeActiveCodes(long orderId);

	void extendValidity(long reservationId, Instant validTo);
}
