package pl.edu.pk.ztb.bagazomat.security;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import pl.edu.pk.ztb.bagazomat.customer.CustomerDirectory;

import java.util.UUID;

/** @author Anton Gorokh */
@RestController
class MeController {

	private final CustomerDirectory customerDirectory;

	MeController(CustomerDirectory customerDirectory) {
		this.customerDirectory = customerDirectory;
	}

	@GetMapping("/api/me")
	public Profile me(@AuthenticationPrincipal Jwt jwt) {
		String phone = customerDirectory.findPhone(UUID.fromString(jwt.getSubject())).orElse(null);
		return new Profile(jwt.getSubject(), jwt.getClaimAsString("name"), jwt.getClaimAsString("email"), phone);
	}

	record Profile(String sub, String name, String email, String phone) {
	}
}
