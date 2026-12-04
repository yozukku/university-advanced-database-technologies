package pl.edu.pk.ztb.bagazomat.access;

import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import pl.edu.pk.ztb.bagazomat.api.NotFoundException;
import pl.edu.pk.ztb.bagazomat.order.Leg;
import pl.edu.pk.ztb.bagazomat.order.LegWindow;
import pl.edu.pk.ztb.bagazomat.order.OrderStore;
import pl.edu.pk.ztb.bagazomat.order.OrderType;
import pl.edu.pk.ztb.bagazomat.order.ReservationStore;

import java.util.List;
import java.util.UUID;

/** @author Anton Gorokh */
@Service
public class AccessCodeService {

	private final AccessCodeStore accessCodeStore;
	private final ReservationStore reservationStore;
	private final OrderStore orderStore;
	private final AccessCodeHmac accessCodeHmac;

	public AccessCodeService(AccessCodeStore accessCodeStore, ReservationStore reservationStore, OrderStore orderStore, AccessCodeHmac accessCodeHmac) {
		this.accessCodeStore = accessCodeStore;
		this.reservationStore = reservationStore;
		this.orderStore = orderStore;
		this.accessCodeHmac = accessCodeHmac;
	}

	@Transactional(propagation = Propagation.MANDATORY)
	public void issueOrderCodes(long orderId, OrderType type) {
		if (type == OrderType.SHIPMENT) {
			issue(reservationStore.findBookedLeg(orderId, Leg.ORIGIN).orElseThrow(), CodePurpose.DROP_OFF, null);
			return;
		}
		LegWindow leg = reservationStore.findBookedLeg(orderId, Leg.STORAGE)
				.orElseThrow();
		issue(leg, CodePurpose.DROP_OFF, null);
		issue(leg, CodePurpose.PICK_UP, null);
	}

	@Transactional(propagation = Propagation.MANDATORY)
	public void issueRecipientPickUpCode(long reservationId, String phone) {
		LegWindow leg = reservationStore.findLeg(reservationId)
				.orElseThrow();
		issue(leg, CodePurpose.PICK_UP, phone);
	}

	List<AccessCodeView> findActiveCodes(Jwt jwt, long orderId) {
		if (!orderStore.isOwner(UUID.fromString(jwt.getSubject()), orderId)) {
			throw new NotFoundException();
		}
		return accessCodeStore.findActiveByOrderId(orderId).stream()
				.map(this::toView)
				.toList();
	}

	List<AccessCodeView> findRecipientCodes(Jwt jwt, long orderId) {
		return accessCodeStore.findActiveForRecipient(UUID.fromString(jwt.getSubject()), orderId).stream()
				.map(this::toView)
				.toList();
	}

	private void issue(LegWindow leg, CodePurpose purpose, String sentToPhone) {
		accessCodeStore.issue(leg.getId(), purpose, sentToPhone, leg.getFrom(), leg.getTo(), this::codeHmacOf);
	}

	private byte[] codeHmacOf(long codeId) {
		return accessCodeHmac.codeHmacOf(accessCodeHmac.pinOf(codeId));
	}

	private AccessCodeView toView(ActiveCode code) {
		return new AccessCodeView(code.getPurpose(), accessCodeHmac.pinOf(code.getId()), code.getValidFrom(), code.getValidTo());
	}
}
