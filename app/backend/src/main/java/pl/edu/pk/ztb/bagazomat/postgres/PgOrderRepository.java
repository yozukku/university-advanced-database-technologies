package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.lockermat.CellSize;
import pl.edu.pk.ztb.bagazomat.order.OrderEvent;
import pl.edu.pk.ztb.bagazomat.order.OrderStatus;
import pl.edu.pk.ztb.bagazomat.order.OrderStore;
import pl.edu.pk.ztb.bagazomat.order.OrderView;
import pl.edu.pk.ztb.bagazomat.order.OwnOrder;

import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface PgOrderRepository extends JpaRepository<Order, Long>, OrderStore {

	String STORAGE_ORDERS = """
			select o.id_ as id, o.number_ as number, o.status_ as status, o.size_ as size, o.price_ as price,
			       (select coalesce(sum(p.amount_), 0) from payment_ p
			        where p.order_id_ = o.id_ and p.refundable_id_ is not null) as paid,
			       (select min(p.completed_at_) from payment_ p
			        where p.order_id_ = o.id_ and p.kind_ = 'CHARGE' and p.status_ = 'COMPLETED') as "paidAt",
			       o.payment_deadline_ as "paymentDeadline", o.created_at_ as "createdAt", o.closed_at_ as "closedAt",
			       r.id_ as "reservationId", r.status_ as "reservationStatus", r.from_ as "from", r.to_ as "to",
			       r.deposited_at_ as "depositedAt", r.collected_at_ as "collectedAt",
			       l.id_ as "lockermatId", l.name_ as "lockermatName", l.address_ as "lockermatAddress", c.number_ as "cellNumber"
			from order_ o
			         join customer_ u on u.id_ = o.customer_id_
			         join reservation_ r on r.order_id_ = o.id_
			         join lockermat_cell_ c on c.id_ = r.cell_id_
			         join lockermat_ l on l.id_ = c.lockermat_id_
			where u.keycloak_id_ = :subject and o.type_ = 'STORAGE'
			""";

	@Override
	default Optional<Long> createStorageOrder(UUID subject, CellSize size, Instant from, Instant to) {
		long id = nextId();
		if (insertStorageOrder(id, numberOf(id), subject, size.name(), from, to) == 0) {
			return Optional.empty();
		}
		return Optional.of(id);
	}

	private static String numberOf(long id) {
		return "BAG-%010d".formatted(id);
	}

	@Override
	default Optional<Long> createShipmentOrder(UUID subject, CellSize size) {
		long id = nextId();
		if (insertShipmentOrder(id, numberOf(id), subject, size.name()) == 0) {
			return Optional.empty();
		}
		return Optional.of(id);
	}

	@Modifying
	@NativeQuery("""
			insert into order_ (id_, number_, customer_id_, type_, size_, tariff_id_, price_, payment_deadline_)
			select :id, :number, u.id_, 'SHIPMENT', t.size_, t.id_, t.shipment_price_, now() + interval '15 minutes'
			from tariff_ t
			         join customer_ u on u.keycloak_id_ = :subject
			where t.size_ = :size
			  and tstzrange(t.valid_from_, t.valid_to_, '[)') @> now()
			""")
	int insertShipmentOrder(long id, String number, UUID subject, String size);

	@NativeQuery("select nextval('order_id_seq_')")
	long nextId();

	@Modifying
	@NativeQuery("""
			insert into order_ (id_, number_, customer_id_, type_, size_, tariff_id_, price_, payment_deadline_)
			select :id, :number, u.id_, 'STORAGE', t.size_, t.id_,
			       t.storage_price_per_day_ * ceil(extract(epoch from (cast(:to as timestamptz) - cast(:from as timestamptz))) / 86400),
			       least(now() + interval '15 minutes', cast(:to as timestamptz))
			from tariff_ t
			         join customer_ u on u.keycloak_id_ = :subject
			where t.size_ = :size
			  and tstzrange(t.valid_from_, t.valid_to_, '[)') @> now()
			  and cast(:to as timestamptz) > now()
			""")
	int insertStorageOrder(long id, String number, UUID subject, String size, Instant from, Instant to);

	@Override
	@NativeQuery(STORAGE_ORDERS + "order by o.created_at_ desc, o.id_ desc")
	List<OrderView> findStorageOrders(UUID subject);

	@Override
	@NativeQuery(STORAGE_ORDERS + "and o.id_ = :id")
	Optional<OrderView> findStorageOrder(UUID subject, long id);

	@Override
	@NativeQuery("""
			select exists (select 1
			               from order_ o
			                        join customer_ u on u.keycloak_id_ = :subject
			                        left join shipment_ s on s.order_id_ = o.id_
			               where o.id_ = :id
			                 and (o.customer_id_ = u.id_ or s.recipient_phone_ = u.phone_))
			""")
	boolean isOwnerOrRecipient(UUID subject, long id);

	@Override
	@NativeQuery("""
			select e.id_ as id, e.at_ as at, e.entity_ as entity, e.action_ as action, e.actor_ ->> 'kind' as "actorKind"
			from audit_event_ e
			where (e.entity_, e.entity_id_) in (select 'ORDER', cast(:id as bigint)
			                                    union all
			                                    select 'RESERVATION', r.id_ from reservation_ r where r.order_id_ = :id
			                                    union all
			                                    select 'PAYMENT', p.id_ from payment_ p where p.order_id_ = :id)
			order by e.at_, e.id_
			""")
	List<OrderEvent> findHistory(long id);

	@Override
	@NativeQuery("""
			select o.status_
			from order_ o
			         join customer_ u on u.id_ = o.customer_id_
			where o.id_ = :id and u.keycloak_id_ = :subject and o.type_ = 'STORAGE'
			for update of o
			""")
	Optional<OrderStatus> lockStorageOrder(UUID subject, long id);

	@Override
	@NativeQuery("""
			select o.status_ as status, o.type_ as type
			from order_ o
			         join customer_ u on u.id_ = o.customer_id_
			where o.id_ = :id and u.keycloak_id_ = :subject
			for update of o
			""")
	Optional<OwnOrder> lockOwnOrder(UUID subject, long id);

	@Override
	@NativeQuery("""
			select exists (select 1 from order_ o join customer_ u on u.id_ = o.customer_id_ where o.id_ = :id and u.keycloak_id_ = :subject)
			""")
	boolean isOwner(UUID subject, long id);

	@Override
	@NativeQuery("select id_ from order_ where id_ = :id for update")
	Optional<Long> lockOrder(long id);

	@Override
	@Modifying
	@NativeQuery("update order_ set status_ = 'PAID' where id_ = :id and status_ = 'AWAITING_PAYMENT'")
	void markPaid(long id);

	@Override
	@Modifying
	@NativeQuery("""
			update order_ o set status_ = 'CANCELLED', closed_at_ = current_timestamp
			where o.id_ = :id and o.status_ in ('AWAITING_PAYMENT', 'PAID')
			  and not exists (select 1 from reservation_ r where r.order_id_ = o.id_ and r.status_ in ('OCCUPIED', 'COMPLETED'))
			""")
	int markCancelled(long id);

	@Override
	@Modifying
	@NativeQuery("""
			update order_ o set status_ = 'COMPLETED', closed_at_ = current_timestamp
			where o.id_ = :id and o.status_ = 'PAID'
			  and not exists (select 1 from reservation_ r where r.order_id_ = o.id_ and r.status_ in ('BOOKED', 'OCCUPIED'))
			""")
	void markCompleted(long id);

	@Override
	@NativeQuery("""
			select id_
			from order_
			where status_ = 'AWAITING_PAYMENT' and payment_deadline_ <= statement_timestamp()
			order by payment_deadline_
			""")
	List<Long> findOverdueOrderIds();

	@Override
	@Modifying
	@NativeQuery("""
			update order_ set status_ = 'EXPIRED', closed_at_ = statement_timestamp()
			where id_ = :id and status_ = 'AWAITING_PAYMENT' and payment_deadline_ <= statement_timestamp()
			""")
	int markExpired(long id);
}
