package pl.edu.pk.ztb.bagazomat.payment;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;

/** @author Anton Gorokh */
public interface PaymentLedger {

	Optional<BigDecimal> findPayableAmount(long orderId);

	long start(long orderId, PaymentKind kind, BigDecimal amount, String provider);

	void complete(long id, String providerRef);

	void fail(long id);

	List<Capture> lockCaptures(long orderId);

	Optional<Long> refund(long captureId, BigDecimal amount);
}
