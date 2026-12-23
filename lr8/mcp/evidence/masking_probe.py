from app.db.session import SessionLocal
from app.services.audit import log_audit
from app.models import AgentAuditLog
with SessionLocal() as s:
    entry = log_audit(s, actor="audit-masking-check", action="masking_probe",
        payload={"password": "probe-password", "nested": {"api_key": "probe-key", "access_token": "probe-token", "safe": "visible"}})
    print("stored_payload:", entry.payload)
    row = s.get(AgentAuditLog, entry.id)
    print("db_payload:", row.payload)
