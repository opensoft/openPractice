<!--
SYNC IMPACT REPORT
==================
Version change: 1.0.0 → 2.0.0
A major amendment changes how one historical test-first evidence gap can be resolved.
This version applies to the constitution only.

Modified principle: III. Test-First Development (NON-NEGOTIABLE), title unchanged.
Added section: One historical evidence decision for Test 16.
Updated section: Development Workflow & Quality Gates, gates 2 and 3.
Removed sections: none.
Compliance review: Principles I and II and the HIPAA safeguards they require are
preserved. The amendment grants no authority to use real data or live services.

Template review:
  - .specify/templates/tasks-template.md ✅ updated to require approval and proof of
    failure before implementation and clarify the order of foundational and parallel tasks.
  - .specify/templates/plan-template.md ✅ unchanged. Its Constitution Check and
    Complexity Tracking table already support recording the decision.
  - .specify/templates/spec-template.md ✅ unchanged. No new product requirements.
  - .specify/templates/checklist-template.md ✅ unchanged. Generic checklist.
  - .specify/templates/constitution-template.md ✅ unchanged. No new default rule.
  - .specify/templates/commands/ is absent.
README and agent guidance do not require changes. No deferred placeholders.
-->

# openPractice Constitution

## Core Principles

### I. HIPAA Compliance by Design (NON-NEGOTIABLE)

Every feature that creates, receives, maintains, or transmits Protected Health
Information (PHI) MUST implement the following safeguards by default, as part
of the feature itself rather than as later hardening:

- Encryption in transit (TLS 1.2+) and encryption at rest for all PHI storage.
- Audit logging of every PHI access: who accessed what, when, and from where,
  written in a form suitable for tamper-evident retention.
- Minimum-necessary role-based access control: each role sees only the data its
  function requires.
- Session controls including automatic logoff on idle.

PHI MUST never appear in source code, test fixtures, seed data, log output,
documentation examples, or commit history. All development and testing uses
synthetic or explicitly de-identified data only.

**Rationale**: openPractice is a medical practice operations platform handling
protected health information and financial data. Retrofitting HIPAA safeguards
after features ship produces unreliable compliance; safeguards must be a design
invariant enforced at specification, planning, and review time.

### II. Security Review Gate for PHI and Financial Flows

A change that touches PHI, financial transactions, authorization decisions,
audit behavior, or integration credentials MUST pass a documented security
review before merge. The review verifies safeguard coverage under Principle I
and checks that the change does not weaken existing controls.

The repository maintains a living security risk analysis (aligned with the
HIPAA Security Rule risk-analysis requirement, 45 CFR §164.308(a)(1)(ii)(A)).
Every feature that changes the attack surface MUST update it in the same change.

Authorization integrity, financial authority, reversibility, provenance, and
auditability are acceptance criteria for operational features — not optional
polish. No autonomous financial or patient-impacting action may be enabled by
default; such actions require explicit human approval flows.

**Rationale**: HIPAA requires ongoing risk management, not a one-time audit.
Encoding the gate into the merge workflow makes compliance continuous and
verifiable instead of aspirational.

### III. Test-First Development (NON-NEGOTIABLE)

All production code is written test-first: tests are written and approved
before implementation, confirmed to fail, then made to pass
(red-green-refactor). No exception based on perceived simplicity.

Additional mandatory testing requirements:

- Contract tests are required for every integration boundary (openChart,
  OpenEMR, MedxFactory, payer/clearinghouse gateways) against the versioned
  contracts described in Principle V.
- Claims, billing, payment, and charge-capture logic MUST include tests proving
  calculation correctness, including boundary and failure cases, before merge.
- Tests MUST NOT depend on real PHI or live external services; they use
  synthetic fixtures and contract doubles.

**Rationale**: In practice-management software, a silent calculation error or
regression can misbill patients, deny claims, or corrupt financial records.
Test-first discipline is the cheapest reliable defense, and uniform enforcement
avoids judgment calls about which code "matters enough."

#### One historical evidence decision for Test 16

Only after the repository owner ratifies this amendment by merge, the owner MAY
accept alternative evidence once for item 2.2 of `add-mvp-patient-portal` (T028).
This applies only to the isolated synthetic MVP and only to the portal changes
already present in this exact pair of review commits.

| Repository | Review commit |
| --- | --- |
| openPractice-code #113 | `f395e37c37b36f04a361a4382d242acbfbf358e4` |
| openPractice-spec #183 | `5328e99fda3b05cabc70125c10af72297933961a` |

The gap concerns missing records of approval or the initial failing run before
implementation. A later rerun cannot establish that sequence. This decision
cannot excuse omitted tests, a known departure from test-first development,
a failing check or an unresolved security finding within the synthetic scope.

The owner MUST document the decision in a separately reviewed, dated addendum
to the feature plan. Include the plan template's Complexity Tracking table
with the justification and rejected alternatives. The addendum serves as the
planning record for gate 2. Identify it by immutable revision and cite it in
the OpenSpec checklist. These evidence records refer to both review commits
without amending them or extending this decision to any new work.

The addendum MUST cover all of the following.

1. Identify the affected changes and tests, preserve available original records
   and list exactly which approvals or initial failing runs remain unverified.
2. Document retrospective regression checks with the test revisions, earlier
   and corrected implementations and observed results. For each affected
   requirement, show the expected failure on the earlier implementation and
   a pass on the candidate. If that comparison is inconclusive, document why
   and provide equivalent negative and positive controls. Leave unresolved
   cases open. Distinguish reproduced failures from original runs.
3. Record independent technical and security reviews of the pair, named reviewers,
   findings and their disposition. Verify all safeguards in Principles I and II,
   including the updated risk analysis, authorization, payment confirmation,
   financial integrity, audit and log hygiene.
4. Link a successful protected CI run with independent approval that verifies
   both exact commits. Retain the synthetic fixtures' scope and test results.
5. Record the owner's explicit acceptance of the listed evidence gaps and
   remaining limitations for this pair. Label the decision as alternative
   evidence. PR approval, CI success or conditional acceptance alone cannot
   complete item 2.2.

Keep item 2.2 open until all conditions are met. All other quality gates,
including the mandatory tests above, still apply. Every later change follows
the ordinary test-first rule, including fixes, conflict resolutions and new
work on either branch. A different pair cannot use this provision.

This decision authorizes no merge, deployment, publication or live processing.
Item 3.4 and T028 still require release-owner disposition, verification of both
merged components and their reviewed assembly pins, and integrated synthetic
checks on those pins. The decision creates no precedent for other work.

### IV. Clinical Boundary & Original Implementation

openPractice owns administrative and financial workflows only: registration,
scheduling, coverage, authorizations, charge capture, claims, remittance,
patient billing, payments, operational tasks, and practice reporting. It MUST
NOT own signed clinical facts, encounters, medication lists, results, or
orders; those belong to openChart or another connected EHR.

openPractice is an original implementation. OpenEMR, Marley/Frappe Healthcare,
other practice-management products, and healthcare standards MAY inform
requirements and interoperability behavior, but their code MUST NOT be copied,
forked, or used as an implementation base.

**Rationale**: The product boundary keeps clinical truth authoritative in the
EHR and prevents divergent clinical records; the originality rule preserves
license independence and architectural freedom.

### V. Versioned Integration Contracts Only

Integration with external systems occurs exclusively through explicit,
versioned API contracts:

- FHIR R4 is preferred where an applicable profile exists (e.g., patient,
  scheduling, coverage exchange).
- Otherwise, versioned REST APIs and webhooks with published schemas.
- Direct database access to another system's schema is prohibited in both
  directions.
- Contract changes are additive within a version; breaking changes require a
  new contract version and a documented migration path.

External automation platforms (including MedxFactory) integrate through
bounded, capability-aware contracts: automation scopes are explicit, revocable,
audited, and never grant blanket system access.

The same discipline applies inside the product: Flutter clients communicate
with the Frappe backend through the same versioned API layer, not through
bypasses or undocumented internals.

**Rationale**: Healthcare deployments mix systems with independent release
cadences. Versioned contracts keep upgrades safe and auditable, make every
integration testable under Principle III, and prevent fragile coupling.

### VI. Deployment Portability

The application MUST run on any standard Frappe bench deployment:
practice-hosted servers, MSP-managed infrastructure, private cloud, or managed
cloud platforms. On-premise/self-hosted parity is a first-class requirement,
not a best-effort port.

Constraints that follow:

- Core code MUST NOT depend on proprietary single-vendor cloud services;
  environment-specific capabilities enter behind configuration and adapters.
- Configuration MUST distinguish environments without code changes.
- Deployment documentation MUST allow an operator without vendor relationships
  to install and operate the system.

**Rationale**: Medical practices vary widely in hosting capability and data
residency needs, and BAA obligations differ by host. Portability protects
deployers from lock-in and keeps hosting choices compatible with each covered
entity's compliance posture.

## Technology Stack Constraints

These constraints implement Principles IV–VI at the stack level:

- **Backend**: Frappe framework (Python). The Frappe application/package name
  is `open_practice`. Data modeling follows Frappe DocType conventions;
  schema changes use standard Frappe migration tooling.
- **Frontend**: Flutter applications deliver staff-facing and patient-facing
  experiences. Frappe Desk remains available for system administration,
  configuration, and back-office operations.
- **API layer**: All Flutter-to-backend communication goes through the same
  versioned API contracts required by Principle V.
- **Interoperability**: FHIR R4 resources are the default interchange format
  for cross-system clinical-adjacent data (patients, coverage, scheduling);
  X12/EDI formats apply to payer transactions where industry practice requires.
- **Runtime commands**: Build, test, and lint commands are defined here in
  AGENTS.md as the first governed implementation establishes them; until then
  no runtime is assumed.

## Development Workflow & Quality Gates

Product and architecture changes follow spec-driven development using OpenSpec
for governance and Spec Kit for feature specification, planning, task
generation, implementation, and analysis. Specs and code live together so each
implementation commit traces to requirements and tests.

Quality gates applied per feature:

1. **Specification gate**: Feature spec exists and has passed clarification;
   PHI-handling features identify their Principle I safeguard plan explicitly.
2. **Planning gate**: Implementation plan passes the Constitution Check derived
   from this file; violations require recorded justification in the plan's
   Complexity Tracking table. For the Test 16 decision only, use the separate
   plan addendum specified in Principle III.
3. **Test-first gate**: Tests exist, were written first, and failed before
   implementation (Principle III). The one historical evidence decision in
   Principle III applies only within its stated limits.
4. **Security gate**: Security review completed for anything touching PHI,
   money, authorizations, or credentials; risk analysis updated (Principle II).
5. **Data gate**: No real PHI, payer credentials, financial account data,
   decrypted records, wallet secrets, or encryption keys in any commit.

A feature is done only when all applicable gates pass and its tests are green.

## Governance

- **Authority**: The repository owner (solo maintainer) ratifies this
  constitution and its amendments. Contributors and AI agents propose changes
  through pull requests; ratification is recorded by merge.
- **Amendment procedure**: Amendments modify this file directly via PR with a
  rationale in the description and an updated Sync Impact Report comment.
- **Versioning**: This constitution follows semantic versioning.
  MAJOR — principle removal, redefinition, or materially incompatible
  governance change. MINOR — new principle/section or material expansion of
  existing guidance. PATCH — clarifications, wording, and non-semantic fixes.
- **Supremacy**: This constitution supersedes conflicting practices,
  documentation, and ad-hoc decisions. Specifications, plans, and tasks MUST
  comply with it; `speckit-analyze` verifies cross-artifact consistency.
- **Compliance review**: Every MAJOR or MINOR amendment includes an explicit
  statement that HIPAA posture (Principles I–II) is preserved or improved.
- **Dates**: Ratified and last-amended dates use ISO 8601 (YYYY-MM-DD).

**Version**: 2.0.0 | **Ratified**: 2026-08-24 | **Last Amended**: 2026-12-20
