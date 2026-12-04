package pl.edu.pk.ztb.bagazomat.payment;

/** @author Anton Gorokh */
public record MockPayment(Result result) {

	public enum Result {
		SUCCESS, FAILURE
	}
}
