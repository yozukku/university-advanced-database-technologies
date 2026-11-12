package pl.edu.pk.ztb.bagazomat.order;

import java.time.Instant;

/** @author Anton Gorokh */
public interface LegWindow {

	Long getId();

	Instant getFrom();

	Instant getTo();
}
