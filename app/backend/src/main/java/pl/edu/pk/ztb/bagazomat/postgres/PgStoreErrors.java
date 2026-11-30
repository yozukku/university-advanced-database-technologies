package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.stereotype.Component;
import pl.edu.pk.ztb.bagazomat.api.StoreErrors;

import java.sql.SQLException;

/** @author Anton Gorokh */
@Component
class PgStoreErrors implements StoreErrors {

	private static final String EXCLUSION_VIOLATION = "23P01";
	private static final String UNIQUE_VIOLATION = "23505";
	private static final String HMAC_WINDOW_EXCLUSION = "access_code_hmac_window__ex";

	@Override
	public boolean isBookingRace(Throwable exception) {
		SQLException cause = sqlCauseOf(exception);
		return cause != null && EXCLUSION_VIOLATION.equals(cause.getSQLState());
	}

	@Override
	public boolean isCodeCollision(Throwable exception) {
		SQLException cause = sqlCauseOf(exception);
		return cause != null && EXCLUSION_VIOLATION.equals(cause.getSQLState()) && cause.getMessage().contains(HMAC_WINDOW_EXCLUSION);
	}

	@Override
	public boolean isConflict(Throwable exception) {
		SQLException cause = sqlCauseOf(exception);
		return cause != null && (EXCLUSION_VIOLATION.equals(cause.getSQLState()) || UNIQUE_VIOLATION.equals(cause.getSQLState()));
	}

	private SQLException sqlCauseOf(Throwable exception) {
		for (Throwable cause = exception; cause != null; cause = cause.getCause()) {
			if (cause instanceof SQLException sqlException) {
				return sqlException;
			}
		}
		return null;
	}
}
