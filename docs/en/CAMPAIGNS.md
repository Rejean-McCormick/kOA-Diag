# Validation campaigns and native tests

Use Validation for intentional execution. Development (`developpement`) is the default 6.0.3 profile; it runs reviewed owner commands against current trusted checkouts, not frozen 6.0.2 release pins. Never execute untrusted checkouts. Plan before execution; inspect owner, exact command, prerequisites, budget and expected writes.

| Profile | Reference budget | Scope |
|---|---:|---|
| `rapide` | 2 min | Essential services, ports, health, IK preflight |
| `intermediaire` | 15 min | Bounded cross-product checks and owner evidence |
| `approfondie` | 60 min | Wider native and cross-application checks; transactional IK is separate |
| `documentaire` | 10 min | Doc Server tests, dynamic resolution, C0 inventory sync check |
| `developpement` | 65 min | Current reviewed native owner tests, independent steps continue after failure/block |

Budgets and command lists are governed by the installed registry/plan; counts are not constants. Development does not require fixed script digests or frozen test counts. This does not weaken owner locks, A7 evidence policies or A11 contract byte checks. Owner `.venv` is preferred where available; no automatic dependency install. Owner suites can create ordinary test/build outputs. GF real tests require explicit `KOA_DIAG_REAL_GF=1` and valid owner GF/RGL paths; without prerequisites they remain blocked. Konstellation/Koreograph native Node tests do not launch a real browser campaign or publish. Use owner recipes for live qualification.

```powershell
py -3 .\Diagnostic-kOA-Digital-Ecosystem-CLI.py campagne developpement --plan --root C:\mycode
# Execute only after reviewing the plan:
py -3 .\Diagnostic-kOA-Digital-Ecosystem-CLI.py campagne developpement --root C:\mycode
```

Development, intermediate and deep plans include the local Wormhole and Workflow Studio Node test suites and OrKestra's Python unit suite. The runner checks each exact C0 supplemental registration and its expected local path before running these trusted owner tests. OrKestra uses the local-snapshot registration. Browser runs and the extended OrKestra workstream campaign remain separate owner commands.

Intermediate and deep plans issue a local HEAD request to the installed Wormhole endpoint at `http://127.0.0.1:47653/`. The check reports when the endpoint is unavailable, returns an error, or declares an HTML fingerprint different from the current checkout. A matching declared fingerprint records local launcher evidence for the tested version.

The deep Konstellation build invokes the installed Astro 7 CLI at `node_modules/astro/bin/astro.mjs`. It requires the owner's local dependencies.

Set `KOA_DIAGNOSTICS_ROOT` to an existing private, absolute directory outside the checkouts to opt into the shared local layout. kOA-Diag writes new campaigns to `<root>/kOA-Diag/runs/<UTC run ID>/`. Compatible owner diagnostics still execute their own commands and write under their own application key. Koali campaigns explicitly select the active `koali-spaces` checkout. The existing campaign lock covers both layouts.

The central `Diagnostics.cmd collect` command checks Daat and diK reports in both layouts. It uses the installed owner verifier and selects the most recent verified run for each diagnostic selection.

Use `--orgo-test-port 21117` for preflight against the dedicated Fakeplant Orgo API. The transversal inventory still checks the registered C0 services. The transaction retains its separate World, attestation and explicit confirmation requirements.

The manual plans include Akor’s owner suite for offline review and synthetic handoffs and Kor’s owner contract checks. The focused Kor service and binding tests use the installed owner environment and require its test dependencies. The intermediate and deep plans separately query Kor’s local `/health/orgo` readiness endpoint. Passing requires HTTP 200 and an explicit authenticated Orgo readiness result. The check initiates no business action or device notification. These plans also invoke Akor’s `--verify-tandem` offline cross-repository review, which asks the current Orgo Worlds and Orgo checkouts to inspect a synthetic plan. Neither Akor check requires a running service.

Stop requests cancel the owned campaign processes; completed writes are not undone. Check final `summary.json`, bounded logs and `native-*.json` in the displayed campaign folder under `reports/Diagnostic-kOA-Digital-Ecosystem/campagnes/`. A cancelled run may lack a final report. Campaign CLI exit codes: 0 PASS, 10 PARTIAL, 20 FAIL; the older LevelUpDiag CLI has different codes. Inspect each step, including skipped/blocked controls. Do not run another campaign concurrently. A8 targeted native tests use their own allowlist, review digest and cancellation controls, distinct from broad Validation campaigns.

The transversal step uses all five expected service IDs as the denominator. An absent registry entry, duplicate essential observation or missing required HTTP response leaves coverage partial. A failed HTTP response remains an error. Quick hub inspection without probes reports HTTP as unexecuted. The quick campaign records the probes it actually runs. The Konnaxion contract step requires a complete unittest summary and at least one passing test after deducting skips and expected failures. A successful process exit alone is insufficient.

See [ports and E2E](PORTS_E2E.md) for explicit isolated transactional authorization. Test success proves only the tested scope. Owner proofs and deployments remain independent.

## Separating scheduled work from pending controls

Each new summary records `execution_coverage`. Read `planned` for the full
scope, `pending_by_design` for steps blocked in the plan, and
`passed_executable` over `executable` for the remaining steps. The executable
denominator includes runtime blocks, skips, timeouts, cancellations and
errors. Check `executable_not_passed` and `missing_results` before drawing any
conclusion. A pending step remains in the plan, its owner verdict and the
campaign verdict. A passing fraction of 19/19 with one pending step still
means PARTIAL for the complete campaign. An owner failure can still yield FAIL.
The UI and CLI show the fraction next to the campaign verdict. Older summaries
keep their original information.

`finished_at_utc` records when the runner recorded a result. This includes
decisions to block or cancel a step. It does not establish when a business
exchange occurred. For a full passive run read the [evidence rules](EVIDENCE.md).
No campaign count authorizes publication or a live transaction.
