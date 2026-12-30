Read AGENTS-shape.md first — the rules of this repository's shape.

This is the assembly root of **openPractice** (`openpractice`): the repository an
engineer clones. It holds `project.yaml`, the pins and the gate, and it mounts
the two legs.

| role | repository | path |
|---|---|---|
| assembly | `opensoft/openPractice` | `.` |
| spec | `opensoft/openPractice-spec` | `spec/` |
| code | `opensoft/openPractice-code` | `code/` |

Everything below this line is openPractice's own. The shape wrote the block above
once and does not pin this file, so how this project is built, tested, reviewed
and released belongs here and nothing upstream will overwrite it.

# Agent Instructions

<!-- OPENSPEC-SPECKIT-GLOBAL:START -->
## Shared OpenSpec/Speckit Protocol

This repo uses the user-global OpenSpec/Speckit workflow instead of duplicating
process rules in every repository.

- Global agent entrypoint: `$HOME/.agents/AGENTS.md`
- Workflow protocol: `$HOME/.agents/protocols/openspec-speckit-workflow.md`
- Bootstrap contract: `$HOME/.agents/protocols/project-agent-bootstrap.md`

Repo-local sections below remain authoritative for project-specific commands,
runtime prerequisites, source-of-truth docs, tests, and deployment constraints.
<!-- OPENSPEC-SPECKIT-GLOBAL:END -->

## Repository Role

openPractice is the public Frappe-native practice-operations foundation. It
must remain independently usable with openChart or another EHR and must not copy
or fork OpenEMR or Marley implementation code.

## Safety and Data

- Never commit real PHI, payer credentials, financial account data, decrypted
  records, wallet secrets, or encryption keys.
- Use synthetic or explicitly de-identified fixtures for development and tests.
- Preserve authorization, financial authority, reversibility, provenance, and
  audit behavior in operational designs.
- Do not enable autonomous financial or patient-impacting actions by default.

## Current Runtime Status

The Frappe application `open_practice` exists and is developed and tested with
synthetic data only. The Status section of `README.md` names the current release
candidate and what is not authorized. Read it before any deployment, live
exchange, billing activation or publication.

| path | holds |
|---|---|
| `code/src/open_practice/` | the Frappe app: DocTypes, patches, adapters and their tests |
| `code/src/claimlab/` | the ClaimLab 837P sandbox |
| `code/apps/` | Flutter patient portal and registry staff apps, and the Python portal demo and rounds walkthrough |
| `code/integrations/openhr_ext/` | the companion Frappe app for openHR |
| `code/tests/` | patient registry, patient portal and group scheduling tests |
| `code/deploy/` | container images, smoke tests and the pinned bench runs |

The default images use Frappe v15. Run these from `code/`:

```sh
# test dependencies, on Python 3.12 as in CI
python -m pip install --only-binary=:all: --require-hashes -r deploy/practicelab/regression-requirements.txt

# regression suite, run on every code pull request
PYTHONPATH=src python -m unittest discover -s src/open_practice/tests -v

# patient registry suite
PYTHONPATH=src python -m unittest discover -s tests/registry -v

# the eleven portal release cases
python3 -I -B scripts/verify_portal_release.py

# install, migrate and check the API on a disposable Frappe bench (Linux and Docker)
bash deploy/registry/run-bench-tests.sh
```

The regression and registry suites read contract schemas from the spec leg,
some of them at an earlier ratified commit. Set the schema variables
(`CONTRACTS_DIR`, `RATIFIED_CLINICAL_FACTS_SCHEMA` and the others) as
`code/.github/workflows/practicelab-smoke.yml` and `registry-qa.yml` do.
Site setup and `bench` commands are in `code/README.md` and
`code/deploy/registry/README.md`.

## Triad layout

- `spec/` (`opensoft/openPractice-spec`): `ideation/`, `openspec/` (OpenSpec changes and canonical specs), and Speckit feature directories `specs/NNN-*`.
- `code/` (`opensoft/openPractice-code`): the implementation and its tests. The Frappe application `open_practice` is in `code/src/open_practice/`. See "Current Runtime Status" above for its commands and limits.
- Run `make bootstrap` and `make validate` from this assembly root. Feature worktrees live under `worktrees/<NNN-feature>/{spec,code}/` and are never committed.
