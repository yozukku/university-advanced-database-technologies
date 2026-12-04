package pl.edu.pk.ztb.bagazomat.order;

import java.math.BigDecimal;
import java.time.Instant;

/** @author Anton Gorokh */
record ExtensionOption(int days, Instant to, BigDecimal price, boolean available, String reason) {
}
