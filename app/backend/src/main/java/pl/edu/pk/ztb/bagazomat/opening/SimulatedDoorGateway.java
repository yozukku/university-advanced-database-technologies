package pl.edu.pk.ztb.bagazomat.opening;

import org.springframework.stereotype.Component;

/** @author Anton Gorokh */
@Component
class SimulatedDoorGateway {

	OpeningResult open(long openingId) {
		return OpeningResult.OPENED;
	}
}
