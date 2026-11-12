package pl.edu.pk.ztb.bagazomat.audit;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.json.JsonMapper;

import java.util.List;

/** @author Anton Gorokh */
@Service
public class AuditWriter {

	private final AuditLog auditLog;
	private final JsonMapper jsonMapper;

	public AuditWriter(AuditLog auditLog, JsonMapper jsonMapper) {
		this.auditLog = auditLog;
		this.jsonMapper = jsonMapper;
	}

	@Transactional(propagation = Propagation.MANDATORY)
	public void write(AuditActor actor, AuditEntity entityType, long entityId, String action, AuditChange... changes) {
		auditLog.append(entityType, entityId, action, jsonMapper.writeValueAsString(actor), jsonMapper.writeValueAsString(List.of(changes)));
	}
}
