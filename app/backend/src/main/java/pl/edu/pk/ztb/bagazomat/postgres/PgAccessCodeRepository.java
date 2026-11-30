package pl.edu.pk.ztb.bagazomat.postgres;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.NativeQuery;
import pl.edu.pk.ztb.bagazomat.access.AccessCodeStore;
import pl.edu.pk.ztb.bagazomat.access.ActiveCode;
import pl.edu.pk.ztb.bagazomat.access.CodePurpose;

import java.time.Instant;
import java.util.List;
import java.util.UUID;
import java.util.function.LongFunction;

/** @author Anton Gorokh */
public interface PgAccessCodeRepository extends JpaRepository<AccessCode, Long>, AccessCodeStore {

	@Override
	default long issue(long reservationId, CodePurpose purpose, String sentToPhone, Instant validFrom, Instant validTo, LongFunction<byte[]> codeHmacOf) {
		long id = nextId();
		insert(id, reservationId, purpose.name(), codeHmacOf.apply(id), sentToPhone, validFrom, validTo);
		return id;
	}

	@NativeQuery("select nextval('access_code_id_seq_')")
	long nextId();

	@Modifying
	@NativeQuery("""
			insert into access_code_ (id_, reservation_id_, purpose_, code_hmac_, sent_to_phone_, valid_from_, valid_to_)
			values (:id, :reservationId, :purpose, :codeHmac, :sentToPhone, cast(:validFrom as timestamptz), cast(:validTo as timestamptz))
			""")
	void insert(long id, long reservationId, String purpose, byte[] codeHmac, String sentToPhone, Instant validFrom, Instant validTo);

	@Override
	@NativeQuery("""
			select a.id_ as id, a.purpose_ as purpose, a.valid_from_ as "validFrom", a.valid_to_ as "validTo"
			from access_code_ a
			         join reservation_ r on r.id_ = a.reservation_id_
			where r.order_id_ = :orderId and r.leg_ <> 'DESTINATION' and a.status_ = 'ACTIVE'
			order by a.id_
			""")
	List<ActiveCode> findActiveByOrderId(long orderId);

	@Override
	@NativeQuery("""
			select a.id_ as id, a.purpose_ as purpose, a.valid_from_ as "validFrom", a.valid_to_ as "validTo"
			from access_code_ a
			         join reservation_ r on r.id_ = a.reservation_id_
			         join shipment_ s on s.order_id_ = r.order_id_
			         join customer_ u on u.phone_ = s.recipient_phone_
			where r.order_id_ = :orderId and r.leg_ = 'DESTINATION' and a.status_ = 'ACTIVE' and a.sent_to_phone_ = u.phone_
			  and u.keycloak_id_ = :subject
			order by a.id_
			""")
	List<ActiveCode> findActiveForRecipient(UUID subject, long orderId);

	@Override
	@Modifying
	@NativeQuery("""
			update access_code_ a set status_ = 'REVOKED'
			from reservation_ r
			where r.id_ = a.reservation_id_ and r.order_id_ = :orderId and a.status_ = 'ACTIVE'
			""")
	void revokeActiveCodes(long orderId);

	@Override
	@Modifying
	@NativeQuery("update access_code_ set valid_to_ = cast(:validTo as timestamptz) where reservation_id_ = :reservationId and status_ = 'ACTIVE'")
	void extendValidity(long reservationId, Instant validTo);
}
