package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.shipment.IncomingShipment;
import pl.edu.pk.ztb.bagazomat.shipment.OutgoingShipment;
import pl.edu.pk.ztb.bagazomat.shipment.ShipmentStore;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** @author Anton Gorokh */
public interface PgShipmentRepository extends JpaRepository<Shipment, Long>, ShipmentStore {

	String INCOMING_SHIPMENTS = """
			select o.id_ as "orderId", r.id_ as "reservationId", o.number_ as number, o.size_ as size, r.status_ as status,
			       origin.id_ as "originLockermatId", origin.name_ as "originName",
			       l.id_ as "lockermatId", l.name_ as "lockermatName", l.address_ as "lockermatAddress", c.number_ as "cellNumber",
			       r.from_ as "from", r.to_ as "to", r.deposited_at_ as "depositedAt", r.collected_at_ as "collectedAt"
			from shipment_ s
			         join customer_ u on u.phone_ = s.recipient_phone_
			         join order_ o on o.id_ = s.order_id_
			         join reservation_ r on r.order_id_ = o.id_
			         join lockermat_cell_ c on c.id_ = r.cell_id_
			         join lockermat_ l on l.id_ = c.lockermat_id_
			         left join lateral (select ol.id_, ol.name_
			                            from reservation_ orr
			                                     join lockermat_cell_ oc on oc.id_ = orr.cell_id_
			                                     join lockermat_ ol on ol.id_ = oc.lockermat_id_
			                            where orr.order_id_ = o.id_ and orr.leg_ = 'ORIGIN'
			                            order by orr.id_ desc
			                            limit 1) origin on true
			where u.keycloak_id_ = :subject and r.leg_ = 'DESTINATION'
			  and (r.status_ = 'OCCUPIED' or (r.status_ = 'COMPLETED' and r.collected_at_ > now() - interval '24 hours'))
			""";

	@Override
	@Modifying
	@NativeQuery("""
			insert into shipment_ (order_id_, recipient_name_, recipient_phone_, declared_value_)
			values (:orderId, :recipientName, :recipientPhone, :declaredValue)
			""")
	void create(long orderId, String recipientName, String recipientPhone, BigDecimal declaredValue);

	String OUTGOING_SHIPMENTS = """
			select o.id_ as "orderId", o.number_ as number, o.status_ as status, o.size_ as size, o.price_ as price,
			       o.payment_deadline_ as "paymentDeadline", o.created_at_ as "createdAt", o.closed_at_ as "closedAt",
			       (select min(p.completed_at_) from payment_ p
			        where p.order_id_ = o.id_ and p.kind_ = 'CHARGE' and p.status_ = 'COMPLETED') as "paidAt",
			       s.recipient_name_ as "recipientName", s.recipient_phone_ as "recipientPhone",
			       ro.id_ as "originReservationId", ro.status_ as "originStatus", lo.id_ as "originLockermatId", lo.name_ as "originName",
			       lo.address_ as "originAddress", co.number_ as "originCellNumber", ro.to_ as "dropOffBy", ro.deposited_at_ as "postedAt",
			       ro.collected_at_ as "transitAt",
			       ld.id_ as "destinationLockermatId", ld.name_ as "destinationName", ld.address_ as "destinationAddress", rd.to_ as "pickUpBy",
			       rd.deposited_at_ as "readyAt", rd.collected_at_ as "pickedAt"
			from order_ o
			         join customer_ u on u.id_ = o.customer_id_
			         join shipment_ s on s.order_id_ = o.id_
			         join reservation_ ro on ro.order_id_ = o.id_ and ro.leg_ = 'ORIGIN'
			         join lockermat_cell_ co on co.id_ = ro.cell_id_
			         join lockermat_ lo on lo.id_ = co.lockermat_id_
			         join reservation_ rd on rd.order_id_ = o.id_ and rd.leg_ = 'DESTINATION'
			         join lockermat_cell_ cd on cd.id_ = rd.cell_id_
			         join lockermat_ ld on ld.id_ = cd.lockermat_id_
			where u.keycloak_id_ = :subject and o.type_ = 'SHIPMENT'
			""";

	@Override
	@NativeQuery(OUTGOING_SHIPMENTS + "order by o.created_at_ desc, o.id_ desc")
	List<OutgoingShipment> findOutgoing(UUID subject);

	@Override
	@NativeQuery(OUTGOING_SHIPMENTS + "and o.id_ = :orderId")
	Optional<OutgoingShipment> findOutgoing(UUID subject, long orderId);

	@Override
	@NativeQuery(INCOMING_SHIPMENTS + "order by o.created_at_ desc, o.id_ desc")
	List<IncomingShipment> findIncoming(UUID subject);

	@Override
	@NativeQuery(INCOMING_SHIPMENTS + "and o.id_ = :orderId")
	Optional<IncomingShipment> findIncoming(UUID subject, long orderId);
}
