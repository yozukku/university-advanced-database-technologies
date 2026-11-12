package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.order.Leg;
import pl.edu.pk.ztb.bagazomat.order.LegWindow;
import pl.edu.pk.ztb.bagazomat.order.ReservationStore;

import java.time.Instant;
import java.util.Optional;

/** @author Anton Gorokh */
public interface PgReservationRepository extends JpaRepository<Reservation, Long>, ReservationStore {

	@Override
	default long book(long orderId, CellSize size, long cellId, Leg leg, Instant from, Instant to) {
		long id = nextId();
		insert(id, orderId, size.name(), cellId, leg.name(), from, to);
		return id;
	}

	@NativeQuery("select nextval('reservation_id_seq_')")
	long nextId();

	@Modifying
	@NativeQuery("""
			insert into reservation_ (id_, order_id_, size_, cell_id_, leg_, from_, to_)
			values (:id, :orderId, :size, :cellId, :leg, cast(:from as timestamptz), cast(:to as timestamptz))
			""")
	void insert(long id, long orderId, String size, long cellId, String leg, Instant from, Instant to);

	@Override
	@Modifying
	@NativeQuery("update reservation_ set status_ = 'CANCELLED' where order_id_ = :orderId and status_ = 'BOOKED'")
	void cancelBookedLegs(long orderId);

	@Override
	@NativeQuery("select id_ as id, from_ as \"from\", to_ as \"to\" from reservation_ where order_id_ = :orderId and status_ = 'BOOKED'")
	Optional<LegWindow> findBookedLeg(long orderId);

	@Override
	@NativeQuery("select id_ as id, from_ as \"from\", to_ as \"to\" from reservation_ where id_ = :reservationId")
	Optional<LegWindow> findLeg(long reservationId);
}
