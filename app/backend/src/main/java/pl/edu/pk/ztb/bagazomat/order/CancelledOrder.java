package pl.edu.pk.ztb.bagazomat.order;

import java.math.BigDecimal;

/** @author Anton Gorokh */
record CancelledOrder(Long id, OrderStatus status, BigDecimal refund) {
}
