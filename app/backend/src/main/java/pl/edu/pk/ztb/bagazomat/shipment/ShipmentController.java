package pl.edu.pk.ztb.bagazomat.shipment;

import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/** @author Anton Gorokh */
@RestController
class ShipmentController {

	private final ShipmentService shipmentService;

	ShipmentController(ShipmentService shipmentService) {
		this.shipmentService = shipmentService;
	}

	@PostMapping("/api/shipments")
	@ResponseStatus(HttpStatus.CREATED)
	public OutgoingShipment create(@AuthenticationPrincipal Jwt jwt, @RequestBody NewShipment request) {
		return shipmentService.create(jwt, request);
	}

	@GetMapping("/api/shipments/outgoing")
	public List<OutgoingShipment> findOutgoing(@AuthenticationPrincipal Jwt jwt) {
		return shipmentService.findOutgoing(jwt);
	}

	@GetMapping("/api/shipments/incoming")
	public List<IncomingShipment> findIncoming(@AuthenticationPrincipal Jwt jwt) {
		return shipmentService.findIncoming(jwt);
	}
}
