# Kestrel — Findings Ledger

Every audit and test session, newest first, and what happened to each finding.
(KE4CON Engineering Standard — `standards/QA.md` and `standards/AUDIT-TRAIL.md`, §2.)

Status: ☑ fixed (name the regression test) · ◐ partial · ☐ open · ⏸ won't-fix (give the reason).

## Adoption audit — KE4CON Engineering Standard v1.5.0 (2026-12-19)

Reviewed 8f34e1e8a2 against Engineering-Standards 6dca62e482 (Full). Confirmed the Claude import, version workflow, Git attributes, ignore file and change log. The applicable standard documents matched upstream. This review covers repository setup. Product behavior remains unverified.

- ☐ Principles and audit trail. Record an independent source, relevant decision and observed result for the scenario below.
- ☐ Documentation. Verify the guide rebuild and drift check or document the equivalent process. No docs/build_all.py was found. Check recovery steps against the current guide.
- ☐ QA and workflow. No .github/workflows/ci.yml found. Locate equivalent checks and document supported targets before claiming coverage.
- ☐ Distribution. Verify release evidence for applicable targets, including signing where required. Record any inapplicable gates with reasons.
- ☐ P17. Using a saved board revision offline, trace a component to the schematic and BOM. Check the footprint against the manufacturer drawing before layout approval. Record first use, repeat use and recovery by supported platform, including elapsed time, errors, prompts and help needed.

## Audit hooks — fill in once, keep current

| Hook | This project |
|---|---|
| **Languages / stack** | |
| **Build command** | |
| **Test command** | |
| **Coverage command** | |
| **Static analysis / lint** | |
| **Run / launch the app** | |
| **Input-parsing surfaces** (fuzz targets, M3) | |
| **Reference oracle** (M2) | |
| **Concurrency hot spots** (M5) | |
| **Security-sensitive surfaces** (M6) | |
| **Real-world side effects** (P8) | |
| **Canonical spec / docs to check against** (M9) | |
| **Known-latent list** | see CLAUDE.md "Unverified on hardware" |

---

## Candidates for the standard

Lessons from this project that may belong in the KE4CON Engineering Standard for every project
(ADOPTION.md, "How the standard grows"). One line each: the rule or method, the evidence, and why it is
general. Mark ☑ with the standard's version once promoted.

- ☐ <rule or method> — evidence: <session / incident> — general because: <reason>.

---

## Sessions

### 2026-12-14 — Engineering Standard 1.4.1 (PR #1)

Compared the 1.2.2 copy at `1fc6a57` with the shared standard. Checked the 11 generated files against `sync_standard.py` output from Engineering-Standards commit `5cca288` with `--no-dotnet`. This check covers the standards files only. Application behavior was outside its scope.

### YYYY-MM-DD — <Method(s), e.g. M1 Multi-Lens + M3 Fuzz> (<who / where / which hardware>)
Scope: <what was covered — and any cap on it>.
- ☑ <finding> — fixed in PR #N. Test: <TestClass.TestName>.
- ☐ <finding> — open: <why deferred>.

---

## Sessions

### 2026-12-12 — Registered under the standard 1.2.2 (Pass 1; tier: Full, provisional)
Registration only: `standards/`, the CLAUDE.md import, this ledger, the changelog and the version check. Not covered: everything else.
- ☐ Adoption audit (Pass 2): compare the project with each document in `standards/`, fill in the audit hooks above, record each gap here.

## 2026-12-19 | P17 review pending

Recover from a missing peripheral while keeping transmit disabled until deliberately enabled. Record assistance needed and results before claiming verification.

## 2026-12-28 — Document cross-check: shielding plan against the receiver decision
Scope: Strategy Chapter 7 against decision-audit item 27, plus the board 4 text in the Board Book and work order. Not covered: any other chapter or document.
- ◐ Chapter 7 did not cover the FPGA and converters on board 4 — requirement written (PR #3). Open: design and measurement (build log open item 32). No regression test: document-only change.

## 2026-12-28 — Read-through of the Stage A guide and scripts
Scope: `stage-a-instructions.md` and `software/spike/`, checked against Raspberry Pi's package lists and a made-up temperature log. Not covered: any run on the CM5.
- ◐ Step 2.3 and both scripts named a package missing from Raspberry Pi OS Trixie — replaced with `raspi-utils` (PR #5). Open: confirm on the CM5. No regression test: document and message text only.
- ◐ The Part 7 overheating check printed the heading line on a clean log — corrected (PR #5). Checked by hand: a clean log prints nothing, a throttled reading prints. No automated test.
