# kOADiag — kOA Digital Ecosystem Diagnostics

## Stabilization and operating policy (A19.2)

Start with [AI operations and the manual operating runbook](docs/ai/OPERATIONS.md). Use existing native tools; no additional orchestration, mandatory owner-signing workflow or A20 development is required for ordinary operations. Advanced evidence remains available under its existing rules. The workstream is frozen; product qualification remains unfinished. New changes require a demonstrated gap or explicit operator decision.

**Product 6.0.3 · alignment stabilized at A19.2 · A14 navigation · A15 documentation and lifecycle maintenance.**

Local-first diagnostic workbench for independent kOA repositories. Observe repository and package versions, dependencies, potential impacts, contract references and candidate files; request owner evidence; run explicitly selected validation campaigns; inspect history and share selected private metadata with GitHub Audit. The tool is not a product owner, release authority or certification service.

## Start here

[Latest ecosystem observation — 31 December 2026](docs/observations/20261231T170131Z-9aef1fc0.md) summarizes the local integral campaign and the isolated Fakeplant test. [Previous observation](docs/observations/20261231T150425Z-2b7c002b.md)

[GitHub Actions](https://github.com/Rejean-McCormick/kOADiag/actions/workflows/ci.yml) runs the diagnostic suite against pinned Interaction Kernel and kOA Linux references.

On Windows, open `Diagnostic-kOA-Digital-Ecosystem.pyw` with the installed Python GUI interpreter (or use the existing launcher). In PowerShell 7 from the checkout:

```powershell
pyw -3 .\Diagnostic-kOA-Digital-Ecosystem.pyw
```

The Overview displays the latest verified archive for the selected root, if present. It does not scan current files or restore qualification. For manual-only operation, use Settings: disable observe at startup, set interval to 0 and disable proof watch; in Synchronization disable automatic scheduling. Private transfer authorization is independent.

- For Kor, Akor, Wormhole, Workflow or OrKestra, open the [native validation guide](docs/en/CAMPAIGNS.md) and review the [current native plan](koa_ecosystem_diag/references/native-validations.v1.json) from the selected ecosystem root.
- For an authorized isolated Fakeplant transaction, open **Validation → Interaction Kernel E2E** and follow the [dedicated port and attestation guide](docs/en/PORTS_E2E.md#dedicated-fakeplant-port).
- [Daily desktop workflow and navigation](docs/en/USER_GUIDE.md)
- [Installation and configuration](docs/en/INSTALLATION.md)
- [Alignment, contract discovery and owner review](docs/en/ALIGNMENT_CONTRACTS.md)
- [Private contract consolidation and owner review campaigns](docs/en/CONTRACT_CONSOLIDATION.md)
- [Signed owner returns and explicit review](docs/en/OWNER_EVIDENCE.md)
- [Qualification readiness and explicit Audit projection](docs/en/QUALIFICATION_READINESS.md)
- [Validation campaigns, executable coverage and pending steps](docs/en/CAMPAIGNS.md)
- [Checking mandatory evidence in each mode](docs/en/EVIDENCE.md#checking-a-new-passive-campaign-against-its-obligations)
- [Architecture and levels](docs/en/ARCHITECTURE.md)
- [CLI reference](docs/en/CLI.md)
- [Evidence and qualification](docs/en/EVIDENCE.md)
- [Ports and isolated E2E](docs/en/PORTS_E2E.md)
- [Private Audit and other integrations](docs/en/INTEGRATIONS.md)
- [Troubleshooting](docs/en/TROUBLESHOOTING.md)
- [Documentation index](docs/README.md) · [Agent instructions](AGENTS.md) · [Change history](CHANGELOG.md)

## Authority and safety

C0 governs the catalogue and portfolio, IK owns internal interaction protocols, Daat owns external integration protocols, and domain/platform owners retain their own contracts and native tests. kOADiag records scoped observations and evidence requests. GitHub Audit is a separate consumer; no transfer is a publication or release approval. Matching bytes, an indexed profile, a clean checkout, and a passing test are distinct facts. Candidate files and historical flows are not adopted dependencies. No automatic global green status or 7.0 release is implied.

Keep local settings, private reports, source bytes, owner traces, credentials and backups out of public sharing. Export only the selected report and review it before handing it to another AI. Existing native test and isolated transaction confirmations remain mandatory. No Git operation is part of overlay installation.

The active documentation is English. French UI labels are retained in parentheses where useful; this is not a localization change. Dated guides, historical proof and legacy release notes remain unchanged. See [source map](docs/en/LEGACY_SOURCES.md) for provenance and known limitations.

The A19 increment added manual [E2E scenario planning](docs/en/E2E_CAMPAIGNS.md) and a shortcut to the guarded IK owner kit. The separate [30 December 2026 owner-kit run](docs/en/PORTS_E2E.md#dated-fakeplant-evidence) recorded a PASS for the isolated scenario. Its result is scoped to that run and does not change A19 qualification or Audit transfer rules.

<!-- koa-public-audit-links:begin -->
**Public audit / Audit public** — [Validations / Validation dashboard](https://rejean-mccormick.github.io/kOA-Graph/index.html#validations) · [Dernier audit / Latest audit](https://rejean-mccormick.github.io/kOA-Graph/audits/latest/)
<!-- koa-public-audit-links:end -->
