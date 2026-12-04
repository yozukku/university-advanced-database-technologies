package pl.edu.pk.ztb.bagazomat.order;

/** @author Anton Gorokh */
public interface OwnOrder {

	OrderStatus getStatus();

	OrderType getType();
}
