# Pstack Codex project kit v4

A project-scoped, offline installation port based on [backnotprop/pstack](https://github.com/backnotprop/pstack), commit `8dc8b6a4d148e04599f0f09ea5043e7a8f87a343` (MIT). This port includes six adapted workflow skills and an additional project-handoff ledger. Upstream files are preserved separately.

## Install on Windows or Linux

Requirements: Python 3.10+ (stdlib only), Git, and Codex installed separately. No npm, pip, model endpoint or global configuration needed by this installer.

Unzip the release, open a terminal in the extracted kit, then run:

```sh
python manage.py install --project "/path/to/your/git/project"
python manage.py install --project "/path/to/your/git/project" --apply
```

On Windows substitute the actual project path (e.g. `D:/projects/example`). On Linux use python3 if python is unavailable. The first command previews; the second installs 7 project-local skills and a hash-checked manifest. It refuses collisions. Open a fresh Codex session rooted in the project and select a skill with $.

- `$automate-me`: interview and propose an approved personal working mode
- `$project-handoff`: define goal and acceptance, durably record progress and resume across sessions
- `$create-verification-skill`: create real verification harness
- `$maintain-verification-skill`: update existing verification harness
- `$reflect`: propose durable skill changes from explicitly scoped evidence
- `$pstack-eval`: compare candidate workflow against baseline
- `$unslop`: clean up writing

Explicit invocation only. Project data stays local; no session-history scan, global config changes, or external publishing. A human must explicitly approve learned rules. Example from project root:

```sh
python .agents/skills/project-handoff/scripts/ledger.py --project . goal release1 --objective "Ship the fix" --done-when "Native tests pass" --next "Reproduce"
python .agents/skills/project-handoff/scripts/ledger.py --project . status
python .agents/skills/project-handoff/scripts/ledger.py --project . handoff --goal release1
```

Learning requires human-provided authorized evidence under .pstack/authorized, propose + exact approval; run ledger.py --help. Never commit private evidence or ledger.sqlite3 and sidecars to a remote. Add local Git excludes as appropriate. This ledger does not automatically sync or authenticate approvals.

## Rollback

```sh
python manage.py rollback --project "/path/to/your/git/project"
python manage.py rollback --project "/path/to/your/git/project" --apply
```

Only unmodified installed files are removed. The ledger and user-authored evidence are retained. To update a previous kit, first use that version to roll back its original installation, then install this kit. Review and back up custom changes first.

See PSTACK-LICENSE.txt and SOURCE.json for attribution and hashes. No production session data is included.
