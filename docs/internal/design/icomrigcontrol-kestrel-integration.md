# IcomRigControl → Kestrel: A Real Integration Path

*Whether the user's own IcomRigControl application — a mature, 20,000-line
rig-control program built for Icom radios — can be ported or adapted to
control Kestrel. Answered by surveying the actual current codebase (two
passes: the first against a stale local checkout, discarded; the second
against the real thing, pulled fresh from GitHub) rather than assumed from
the name. The honest answer: not a drop-in port, but the majority of the
codebase carries over, and one component already speaks almost exactly the
protocol Kestrel committed to a day earlier. August 2026.*

## In a nutshell

IcomRigControl has **no rig abstraction to plug a new backend into** —
its `Transceiver` class is concrete and Icom-CI-V-specific, and every
layer above it (Services, ViewModels, the web remote server) is typed
directly against that concrete class rather than an interface. So this
is not "swap an engine behind an existing abstraction"; a real interface
would have to be introduced. But that finding undersells the project:
**over half its ~20,000 lines are already radio-agnostic** — the entire
QSO-logging/ADIF/DX-cluster/APRS/awards/scheduler feature layer never
touches CI-V, a full-duplex audio engine (`RemoteAudioLink.cs`) has zero
Icom awareness by its own design, and the cross-platform audio/UI
scaffolding (Windows/macOS/Linux, including a documented Raspberry Pi
target) is reusable outright. The one finding worth building on
deliberately: **`WebRemoteServer`'s wire protocol — JSON telemetry and
commands plus raw PCM audio over WebSocket — is already generic, not
Icom-specific**, and its shape (frequency, mode, PTT, meters, plus
binary audio) is close to a working prototype of the JSON-control-plus-
audio-streaming API Kestrel committed to one day before this survey ran
(build log 2026-08-19 (j)). Aligning the two deliberately, rather than
by accident, is this document's main recommendation.

## 1. What IcomRigControl is

A real, actively maintained application — not a prototype. C#/.NET 10,
Avalonia UI (genuinely cross-platform: Windows, macOS, and Linux are all
documented and tested, including a headless Raspberry Pi deployment
target), ~20,000 lines across five projects, 72 test files and roughly
357 test methods. It speaks Icom's CI-V protocol directly to the
radio — no dependency on Icom's own RS-BA1 software anywhere — over USB
serial or the project's own token-authenticated TCP relay. Feature set
goes far beyond rig control: QSO logging with ADIF/LoTW/HRD/N1MM/WSJT-X
integration, callsign lookups, a DX cluster client, propagation data,
CW/RTTY decode, a CW keyer and voice-memory sender, an awards tracker, a
station scheduler, push notifications, a "Band DVR" record-and-rewind
feature, an HF APRS beacon and receiver, and a browser-based remote
control surface with live audio and waterfall. The project's own
`CLAUDE.md` records fourteen phases, most marked complete.

**Verification note, recorded because it happened during this survey:**
the first read of this codebase was run against a local checkout that
turned out to be 110 commits behind GitHub — stale by about a month of
active development, missing the web remote server, the Band DVR, HF
APRS, and CW/RTTY decode entirely. The user caught this independently.
The checkout was fast-forwarded to match `origin/main` (a clean,
zero-risk fast-forward — no local commits existed that weren't already
on GitHub) before any conclusion in this document was drawn. Recorded
as the same category of lesson as this project's own house-style
correction: check the real, current artifact, not a copy that might be
old.

## 2. The architectural reality: no rig abstraction exists

`IcomRigControl.RigModel/Transceiver.cs` is a concrete class, not an
interface implementation. Its constructor takes an `ICivTransport` (an
abstraction over *how bytes move* — serial vs. TCP — not over *what the
bytes mean*) and a `RadioModel` enum value. Internally it owns a
`CivFrameBuilder`/`CivFrameParser` pair and its public methods
(`SetFrequencyAsync`, `SetModeAsync`, `SetPttAsync`, `ReadMemoryChannelAsync`,
`StartScopeAsync`) are direct wrappers over specific CI-V command bytes.
`ApplyFrame()`, the method that turns incoming bytes into state changes,
is a `switch` on raw CI-V command constants.

`RadioModel` — the enum distinguishing the IC-7300, IC-7300MK2, and
IC-705 — is not a protocol selector. It selects one byte: the CI-V bus
address. The project's own scope-lock decision (`CLAUDE.md`, and the
commit that recorded it) states this explicitly: all three supported
radios "share the same CI-V command/sub-command set," so adding IC-705
support cost one enum value and one switch arm. That tells us nothing
about the difficulty of adding a *fourth, non-Icom* radio — three
addresses on one identical protocol is a different problem from two
different protocols behind one interface.

**The same scope-lock decision states the project's own philosophy for
this exact situation**, worth quoting because it is directly relevant:
*"If broad multi-radio control is ever wanted, the right path is
delegating the generic tier to Hamlib/rigctld, not hand-coding untested
per-radio CI-V."* Section 6 returns to this as the lightweight fallback.

Every service that needs live rig data — `ActivityLogger`,
`AprsBeaconService`, `RemoteAudioViewModel`, `WebRemoteViewModel`, and
others — takes a concrete `Transceiver` in its constructor, not an
interface. So the coupling to CI-V is architectural (baked into what
type things depend on), not merely a matter of a few Icom-specific
files.

## 3. What is genuinely Icom-only

Confined to a small, well-isolated set of files, which is itself a good
sign — CI-V's byte-level concerns do not leak into the UI or Services
layers (confirmed by grep: the only reference to CI-V frame classes
outside `CivEngine`/`RigModel` is the UI's own simulated-radio demo
mode, which is expected). What would not carry over to Kestrel:

- `CivCommands.cs` — Icom's command/subcommand byte table.
- `CivFrameBuilder.cs` / `CivFrameParser.cs` — CI-V's specific frame
  format (`FE FE <addr> <ctrl> <cmd> <subcmd> <data> FD`) and a
  subcommand-presence heuristic keyed to CI-V's exact command numbers.
- `BcdCodec.cs` — Icom's reversed-nibble binary-coded-decimal frequency
  encoding, a format specific to this protocol family.
- `MeterDecoder.cs` / `ScopeDataDecoder.cs` — Icom's specific meter and
  waterfall byte formats.
- `Transceiver.ApplyFrame()` and its CI-V-shaped public surface — the
  *semantics*, one layer above the raw bytes, are also CI-V's own.

## 4. What carries over close to as-is

This is the finding that changes "port" from "rewrite" to "extend":

| Component | Lines | Reuse |
|---|---|---|
| Services layer (logging, ADIF, DX cluster, APRS, awards, scheduler, lookups, LoTW/HRD/N1MM) | 5,924 | **Unchanged** — consumes generic telemetry (frequency/mode/meters), never CI-V directly |
| `RemoteAudioLink.cs` | 206 | **Unchanged** — its own doc comment states it carries no CI-V and runs independently of the rig link |
| Cross-platform audio (`IAudioCapture`/`IAudioPlayer`, Windows/macOS/Linux implementations) | — | **Unchanged** — already covers Linux, relevant since Kestrel's CM5 is Linux |
| Avalonia UI shell and window/ViewModel patterns | 4,367 | **Pattern reusable**; specific bindings need a new backend |
| The `ICivTransport`-style transport abstraction (serial vs. TCP) | — | **Pattern reusable** for a Kestrel transport (USB CDC-ACM vs. network) |

Roughly 10,000 of the ~14,000 non-test lines are in this category or
close to it. The genuinely Icom-specific code (§3) is under 1,000
lines.

## 5. The finding worth acting on: `WebRemoteServer` already speaks close to Kestrel's language

`WebRemoteServer.cs` (a hand-rolled HTTP/WebSocket server, not
ASP.NET — the "Kestrel" name collision between this radio project and
the unrelated ASP.NET web server component is coincidental and worth
flagging once, here, so it never causes confusion again) was checked
specifically for Icom-specificity: grepping its companion HTML/JS page
for CI-V or Icom terms turns up only cosmetic page titles. The actual
wire protocol is:

- **Control, over JSON text frames**: a `state` object pushed at ~5 Hz
  with `freq, mode, ptt, s, power, swr, alc, volts, amps` — generic
  radio telemetry, not a CI-V byte dump — plus a `scope` object
  (`center, span, data[]`) for the waterfall. Commands arrive the same
  way: `{"cmd":"freq","hz":...}`, `{"cmd":"mode","mode":...}`,
  `{"cmd":"ptt","on":...}`.
- **Audio, over binary WebSocket frames**: raw 16-bit PCM, chosen
  explicitly (per the project's own notes) over Opus for "simplicity,
  universal phone support" — no app install, works from a browser.

Compare this to what Kestrel committed to **one day before this survey
ran** (build log 2026-08-19 (j)): a network API carrying JSON control
messages plus binary streams that now explicitly include receive and
transmit audio, framed with sequence numbers and drop-don't-stall
discipline. The shape is close enough — generic radio telemetry in
JSON, audio as a separate binary stream — that this reads less like a
coincidence and more like **the same design problem solved twice,
independently, by the same person**, a day apart. That is worth using
rather than re-deriving.

> **NOTE:** `WebRemoteServer` is currently constructed against the
> concrete `Transceiver`, so it is not automatically radio-agnostic in
> practice today — it would need the same interface-extraction work as
> everything else in §6. What is already true is that its *wire
> protocol* (the JSON schema and the audio framing) carries no Icom
> assumptions and could plausibly serve a Kestrel backend's data
> without modification.

## 6. The real path to an integration, sized honestly

1. **Extract an `IRig` interface** from `Transceiver`'s current public
   surface. This is more tractable than it sounds: the surface
   (`SetFrequencyAsync`, `SetModeAsync`, `SetPttAsync`,
   `FrequencyChanged`, `ModeChanged`, `MeterUpdated`, `WaveformUpdated`)
   is already reasonably generic in its naming — it does not read
   `SetCivFrequency` or expose raw frame bytes.
2. **Write a new backend class** implementing that interface and
   speaking Kestrel's protocol instead of CI-V. Two candidate targets,
   not mutually exclusive:
   - **Kestrel's TS-480 CAT layer** — simple, text-based, but limited
     vocabulary (no native meters/SWR/ALC beyond what TS-480 itself
     defines).
   - **Kestrel's native network API**, once its contract is written —
     the better architectural fit, given §5, and the one this document
     recommends designing toward.
3. **Retrofit Services, the ViewModels, and `WebRemoteServer` to depend
   on `IRig`** instead of the concrete `Transceiver`. Mechanical and
   touches many files, but is not a rewrite — the logic in each of
   those files does not change, only what type it holds a reference to.
4. **New, smaller protocol files** replace the CI-V trio (§3) — likely
   simpler to write than their CI-V counterparts, since a JSON protocol
   needs no custom BCD codec and no frame-boundary heuristic.

The result, if carried through: one application that can drive either
an Icom radio or Kestrel, sharing its entire logging, DX cluster, APRS,
awards, scheduler, and web-remote feature set across both.

## 7. The lightweight fallback

If the full interface-extraction work is more than is wanted right now,
the project's own scope-lock commit already named the answer for
"support a radio without hand-writing its protocol": **delegate to
Hamlib/rigctld.** Kestrel's TS-480 CAT layer is a protocol Hamlib
already drives maturely, so a `rigctld`-backed `IRig` implementation
would let IcomRigControl control Kestrel (and, in principle, anything
else Hamlib supports) without a Kestrel-specific backend at all. The
honest cost: rigctld's abstraction is command/meter-level, not
spectrum-level, so the waterfall and live scope in `WebRemoteServer`
would have no data source through this path — full integration (§6)
is what recovers that.

## 8. What this means for Kestrel's own design record

**No hardware or architecture decision changes.** This document's value
is forward-looking, for the network API contract Chapter 4 already
defers to post-first-light work:

- **Recommendation for that future contract document**: check its JSON
  field naming against `WebRemoteServer`'s existing schema
  (`freq`/`mode`/`ptt`/`s`/`power`/`swr`/`alc`/`volts`/`amps`) as a
  real, working precedent before inventing new names. Alignment costs
  nothing at design time and means IcomRigControl becomes a working
  client for Kestrel's native API with minimal duplicate protocol
  design on either side.
- **Recorded as a real candidate consumer** of the network API and of
  KISS-TCP (Chapter 4, committed 2026-08-18) — IcomRigControl's own HF
  APRS work (its own commit history notes it was built specifically
  because APRS-Command is VHF-only) is a second, independent piece of
  the user's own software that a Kestrel-native protocol could serve
  directly, alongside APRS-Command.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-08-19 | First edition: two research passes (the first discarded as stale, the second against the current GitHub `main`) establish that IcomRigControl has no existing rig abstraction, that roughly ten thousand of its ~14,000 non-test lines are radio-agnostic and reusable, and that `WebRemoteServer`'s wire protocol already closely resembles the network API Kestrel committed to one day earlier. Recommends schema alignment when that contract is written, and records the lightweight Hamlib/rigctld fallback the project's own prior scope-lock decision already named. |
