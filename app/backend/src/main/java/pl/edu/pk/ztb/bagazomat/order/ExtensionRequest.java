package pl.edu.pk.ztb.bagazomat.order;

import pl.edu.pk.ztb.bagazomat.payment.MockPayment;

/** @author Anton Gorokh */
record ExtensionRequest(Integer days, MockPayment.Result result) {
}
