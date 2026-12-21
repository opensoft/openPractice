# openPractice

openPractice is a Frappe-native, open-source medical practice operations,
scheduling, billing, and revenue-cycle platform.

## Status

This branch assembles the **v0.3.0 portal source candidate** for isolated
testing with fictional data. It combines one login and family registration,
group scheduling and facility rounds, and practice planning. Keep the
v0.2.1 stabilization revisions and their release decision separate.

From `code/` with the test dependencies installed, run
`python3 -I -B scripts/verify_portal_release.py` and compare the JSON with
[the eleven source results](spec/releases/v0.3.0-evidence.md). See the
[walkthrough](code/apps/rounds_lab/README.md) and
[installed checks and recovery](spec/specs/006-practice-web-portals/release-handoff.md).
The source profile uses simulated authority and in-memory scheduling.
No deployment, live exchange, billing activation or publication is authorized.

Update the staff workspace and booking API together. New bookings require a
clinician from the selected practice and an `Idempotency-Key`. If a reply is
lost, check the original day before refreshing or signing out. **Retry original
booking** in the same signed-in tab resends the original request and key,
even after edits. After a reload, check the schedule before booking again.
See the [booking contract](spec/specs/002-patient-registry/contracts/registry-api.md#retry-a-booking).

## Product boundary

openPractice will own administrative and financial workflows, including
registration, scheduling, coverage, authorizations, charge capture, claims,
remittance, patient billing, payments, operational tasks, and practice
reporting.

It will not own signed clinical facts, encounters, medication lists, results,
or orders; those belong to [openChart](https://github.com/opensoft/openChart)
or another connected EHR. MedxFactory may automate openPractice operations
through bounded, capability-aware integration contracts.

## Original implementation

openPractice is an original Frappe application. OpenEMR, Marley/Frappe
Healthcare, other practice-management products, and healthcare standards may
guide requirements and interoperability behavior, but their code is not an
implementation base for this project. openPractice is not an OpenEMR or Marley
fork.

## Spec-driven development

Product and architecture changes use OpenSpec for governance and Spec Kit for
feature specification, planning, implementation, and verification.

- OpenSpec governance lives under `spec/openspec/`.
- Speckit features live under `spec/specs/`.
- The implementation lives under `code/`.
- The pin commit in this assembly root links the two legs, so each
  implementation commit stays traceable to the requirements and tests it
  satisfies.

See [AGENTS.md](AGENTS.md) for the shared workflow and repository constraints,
and [AGENTS-shape.md](AGENTS-shape.md) for the rules of this repository's
shape, including how a leg is advanced.

## Get started

```sh
git clone --recurse-submodules https://github.com/opensoft/openPractice.git
cd openPractice
make bootstrap
```

`make bootstrap` puts each leg on the `main` branch at its pinned commit
where that loses no commit, says why where it does not, and runs the
validators. `make validate` runs the same checks CI does.

## The three legs

| role | repository | path | holds |
|---|---|---|---|
| assembly | `opensoft/openPractice` | `.` | this manifest, the pins, the gate |
| spec | `opensoft/openPractice-spec` | `spec/` | requirements, decisions, acceptance |
| code | `opensoft/openPractice-code` | `code/` | the implementation and its tests |

All three carry the GitHub topic `xf-project-openpractice`, so the
organisation's own search surfaces the group without a checkout.

Adopted in place from [opensoft/openRepoShape](https://github.com/opensoft/openRepoShape)
at `4bf963f0ca416b142652bb608cafe5c76d893faa`. Elected by Brett Heap on
2026-11-14, against `openxFactory docs/project-repo-schema.md`.

## License

Licensed under the [Apache License 2.0](LICENSE).

Never commit real patient information, payer credentials, financial account
data, decrypted records, wallet secrets, or encryption keys to this repository.
