package pl.edu.pk.ztb.bagazomat.demo;

import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionTemplate;

/** @author Anton Gorokh */
@Service
@Profile("dev")
class DemoService {

	private final DemoStore demoStore;
	private final TransactionTemplate transactionTemplate;

	DemoService(DemoStore demoStore, TransactionTemplate transactionTemplate) {
		this.demoStore = demoStore;
		this.transactionTemplate = transactionTemplate;
	}

	void reset() {
		transactionTemplate.executeWithoutResult(status -> demoStore.reset());
	}
}
