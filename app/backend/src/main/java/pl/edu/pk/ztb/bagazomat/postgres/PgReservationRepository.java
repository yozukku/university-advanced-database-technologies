package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.order.ExtendableLeg;
import pl.edu.pk.ztb.bagazomat.order.Leg;
import pl.edu.pk.ztb.bagazomat.order.LegWindow;
import pl.edu.pk.ztb.bagazomat.order.ReservationStore;

import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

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

	@NativeQuery("""
			select id_ as id, from_ as "from", to_ as "to" from reservation_ where order_id_ = :orderId and leg_ = :leg and status_ = 'BOOKED'
			""")
	Optional<LegWindow> findBookedLeg(long orderId, String leg);

	@Override
	default Optional<LegWindow> findBookedLeg(long orderId, Leg leg) {
		return findBookedLeg(orderId, leg.name());
	}

	@Override
	@NativeQuery("select id_ as id, from_ as \"from\", to_ as \"to\" from reservation_ where id_ = :reservationId")
	Optional<LegWindow> findLeg(long reservationId);

	@Override
	@NativeQuery("""
			select r.id_ as "reservationId", c.lockermat_id_ as "lockermatId", r.from_ as "from", r.to_ as "to", t.storage_price_per_day_ as "pricePerDay"
			from order_ o
			         join customer_ u on u.id_ = o.customer_id_
			         join reservation_ r on r.order_id_ = o.id_
			         join lockermat_cell_ c on c.id_ = r.cell_id_
			         join tariff_ t on t.id_ = o.tariff_id_
			where o.id_ = :orderId and u.keycloak_id_ = :subject and o.type_ = 'STORAGE' and o.status_ = 'PAID'
			  and r.leg_ = 'STORAGE' and r.status_ in ('BOOKED', 'OCCUPIED')
			""")
	Optional<ExtendableLeg> findExtendableLeg(UUID subject, long orderId);

	@Override
	@NativeQuery("""
			select exists (select 1
			               from reservation_ r
			                        join reservation_ x on x.cell_id_ = r.cell_id_ and x.id_ <> r.id_
			               where r.id_ = :reservationId and x.status_ in ('BOOKED', 'OCCUPIED')
			                 and tstzrange(x.from_, x.to_, '[)') && tstzrange(cast(:from as timestamptz), cast(:to as timestamptz), '[)'))
			""")
	boolean overlapsOtherLeg(long reservationId, Instant from, Instant to);

	@Override
	@Modifying
	@NativeQuery("update reservation_ set to_ = cast(:to as timestamptz) where id_ = :reservationId and status_ in ('BOOKED', 'OCCUPIED')")
	void moveEnd(long reservationId, Instant to);
}
