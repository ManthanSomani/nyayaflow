# Security, ethics, and limitations

## Implemented

- PBKDF2-hashed demo secrets with per-user salts
- Signed, expiring JWT sessions and route-level role checks
- Pydantic bounds for login, cases, statuses, and agreement notes
- Restricted CORS origins and methods
- Server-side Gemini requests; no browser API key
- Synthetic identities, deterministic reset, and visible non-affiliation notices

## Ethical position

The rules are an engineering baseline, not a judicial risk score. Values labelled probability are demo heuristics, not statistically validated estimates. They must not determine liberty, legal rights, access to justice, settlement pressure, or case outcome. Any real research would require representative data governance, legal authority, contestability, accessibility, bias analysis, human oversight, documented validation, and independent review.

## Not production-ready

A real system needs government-approved identity and authorization, MFA, audit trails, migration management, encryption/rotation, record retention, evidence storage, malware scanning, tenancy boundaries, accessibility testing, observability, incident response, backups/disaster recovery, DPIA/legal assessment, and a threat model. The public demo secret is intentionally not security for a real service.

Do not enter real identities, legal facts, evidence, or contact information. Report security problems privately to the repository owner.
