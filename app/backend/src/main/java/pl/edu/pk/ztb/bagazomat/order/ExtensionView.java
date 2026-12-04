package pl.edu.pk.ztb.bagazomat.order;

import pl.edu.pk.ztb.bagazomat.payment.PaymentStatus;

import java.math.BigDecimal;
import java.time.Instant;

/** @author Anton Gorokh */
record ExtensionView(Long paymentId, PaymentStatus status, BigDecimal amount, Instant to) {
}
