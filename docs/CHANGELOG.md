# Kestrel — Change Log

A running list of changes, newest first, so you can see at a glance what was done and when. Each entry
notes the pull request (PR) it landed in, so it can always be traced back in the git history.
(KE4CON Engineering Standard — `standards/AUDIT-TRAIL.md`, §1.)

---

## 2026-12-30 — Noise checks on the circuit boards

- **Made noise checks required before boards are ordered (PR #6).** Board 4 gets a hand-routed receive area and a computer simulation of noise; boards 5 and 8 get a noise review. Passing the layout rules does not show that a board is quiet.

## 2026-12-28 — Stage A guide corrected

- **Fixed two mistakes in the 24-hour timing test guide (PR #5).** The setup step now installs a package that exists on the current Raspberry Pi OS, and the overheating check no longer prints a line after a good run. Not yet tried on the Compute Module 5.

## 2026-12-28 — One live repository

- **Added a rule that all work uses `KE4CON/Kestrel-Transceiver` (PR #4).** The old address quietly leads to the archive, and work was once read from there by mistake.

## 2026-12-28 — Shielding for board 4

- **Added a shield fence to the plan for board 4 (PR #3).** Board 4 now holds a fast converter and a programmable chip next to the antenna signal, and the shielding plan had not caught up. This is a design requirement; nothing is built or measured yet.

## 2026-12-19 — Engineering foundation

- Align Codex and Claude with the Full tier. Record review gaps and the proposed recovery exercise in the findings ledger. No runtime changes.

## 2026-12-19 — Emergency operations

- Sync KE4CON 1.5.0 for Claude and Codex. P17 review remains open. No operator trial is claimed.

## 2026-12-14

- **Engineering Standard 1.4.1 (PR #1).** Updated the shared rules from 1.2.2. Before proposing a change, check prior decisions, corrections and commitments. Explain what changed and keep the approved choice until the owner agrees to a replacement.

## 2026-12-12

### Kestrel is public — as a fresh copy, without other people's design files

Kestrel now lives in the public repository `KE4CON/Kestrel-Transceiver`. It is a fresh copy of the project as
it stood on 2026-12-12 (private repository at commit `5a27c3b`), without the earlier history, because that
history holds copies of other people's files that the project kept only for its own build: Raspberry Pi's
CM5 IO Board KiCad files, the K9HZ and T41 Gerbers, their published parts lists, and the workbook and PDF
compiled verbatim from those lists. None of those is republished; each folder's README says where to
download the originals, and `.gitignore` keeps local copies out of the repository. Nothing of Kestrel's own
design was removed, and no board design used the vendor library. The full history stays in the owner's
private `Kestrel-Archive` repository.

### Adopted the KE4CON Engineering Standard 1.2.2 — registration (Pass 1)

This project now follows the KE4CON Engineering Standard: a copy is in `standards/`, CLAUDE.md imports its one-page summary, and a weekly check warns when the copy falls behind. Nothing in the project's code or documents changed. The adoption audit (comparing the project with every part of the standard and fixing the gaps) follows in later pull requests; its findings go in `docs/internal/audit/FINDINGS.md`.

---

## History before the changelog

To be summarized during the adoption audit from the git history and the project's own notes.
