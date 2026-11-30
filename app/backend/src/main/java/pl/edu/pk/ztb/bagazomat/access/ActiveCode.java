package pl.edu.pk.ztb.bagazomat.access;

import java.time.Instant;

/** @author Anton Gorokh */
public interface ActiveCode {

	Long getId();

	CodePurpose getPurpose();

	Instant getValidFrom();

	Instant getValidTo();
}
