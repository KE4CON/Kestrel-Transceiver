"""Clock-vs-band harmonic planner: the computed seed for open question E3.

Simulates (deterministically — this is arithmetic, not a field solver)
where every fixed-frequency oscillator's harmonics land relative to the
amateur bands Kestrel receives, with realistic frequency tolerances, and
scans candidate switching-regulator frequencies for the ones whose
low-order harmonics stay out of every band.

What this can honestly claim: WHERE each spur can land (frequency
planning). What it cannot claim: HOW STRONG any spur will be — amplitude
depends on layout, shielding, and coupling, which is what the V1/V2
measurements exist for. A "hit" here means "this frequency needs a
containment plan," not "this will be audible."

Usage:
    python3 clock_plan.py            # prints a Markdown report to stdout

No dependencies beyond the standard library.
"""

# US amateur allocations, MHz, 160 m through 6 m (60 m listed as its
# channelized span). Kestrel's receive range per the architecture study.
BANDS = [
    ("160 m", 1.800, 2.000),
    ("80 m", 3.500, 4.000),
    ("60 m", 5.3305, 5.4065),
    ("40 m", 7.000, 7.300),
    ("30 m", 10.100, 10.150),
    ("20 m", 14.000, 14.350),
    ("17 m", 18.068, 18.168),
    ("15 m", 21.000, 21.450),
    ("12 m", 24.890, 24.990),
    ("10 m", 28.000, 29.700),
    ("6 m", 50.000, 54.000),
]

TOP_MHZ = 54.0
NEAR_MISS_MHZ = 0.100   # flag harmonics this close to a band edge

# Crystal oscillators: (name, MHz, fractional tolerance).
# 100 ppm covers crystal tolerance + aging generously; TCXOs are tighter.
CRYSTALS = [
    ("Ethernet PHY reference", 25.000, 100e-6),
    ("GPS module TCXO (typ.)", 26.000, 100e-6),
    ("CM5 main oscillator", 54.000, 100e-6),
    ("Pico 2 (RP2350) crystal", 12.000, 100e-6),
    ("Codec MCLK option A", 24.576, 100e-6),
    ("Codec MCLK option B", 49.152, 100e-6),
    ("Si5351 TCXO option 25", 25.000, 100e-6),
    ("Si5351 TCXO option 26", 26.000, 100e-6),
    ("Si5351 TCXO option 27", 27.000, 100e-6),
    ("USB HS microframe comb", 0.008, 500e-6),   # 8 kHz envelope comb
]

# Switching-regulator scan: candidate fundamentals, kHz. Typical buck
# controllers in this power class run 200 kHz-2.2 MHz. Tolerance ±3%
# (fixed-frequency parts hold a few percent over line/load/temp).
SW_SCAN_KHZ = range(200, 2201, 5)
SW_TOL = 0.03


def band_hit(lo, hi):
    """Return the band a [lo, hi] MHz window overlaps, else None."""
    for name, blo, bhi in BANDS:
        if lo <= bhi and hi >= blo:
            return name
    return None


def nearest_edge(f):
    """Distance (MHz) from f to the nearest band edge, and that band."""
    best = None
    for name, blo, bhi in BANDS:
        if blo <= f <= bhi:
            return 0.0, name
        d = min(abs(f - blo), abs(f - bhi))
        if best is None or d < best[0]:
            best = (d, name)
    return best


def crystal_report():
    print("### Crystal harmonics vs. bands (tolerance-widened)\n")
    print("| Oscillator | Harmonic | Frequency (MHz) | Result |")
    print("|---|---|---|---|")
    for name, mhz, tol in CRYSTALS:
        # A comb finer than the narrowest band lands in every band by
        # construction - summarize per band instead of enumerating lines.
        if mhz < min(bhi - blo for _, blo, bhi in BANDS):
            counts = []
            for bname, blo, bhi in BANDS:
                n_lines = int(bhi / mhz) - int(blo / mhz)
                counts.append(f"{bname}: {n_lines}")
            print(f"| {name} | comb, {mhz*1000:.0f} kHz spacing | up to "
                  f"{TOP_MHZ:.0f} | in every band by construction "
                  f"({'; '.join(counts[:3])}; …) |")
            continue
        n = 1
        rows = 0
        while n * mhz <= TOP_MHZ + 1:
            f = n * mhz
            lo, hi = f * (1 - tol), f * (1 + tol)
            hit = band_hit(lo, hi)
            if hit:
                print(f"| {name} | {n}× | {f:.4f} | **IN {hit}** |")
                rows += 1
            else:
                d, near = nearest_edge(f)
                if d <= NEAR_MISS_MHZ:
                    print(f"| {name} | {n}× | {f:.4f} | near miss: "
                          f"{d*1000:.0f} kHz from {near} |")
                    rows += 1
            n += 1
        if rows == 0:
            print(f"| {name} | — | — | all harmonics clear |")
    print()


def switcher_scan():
    print("### Switching-frequency scan (±3% tolerance)\n")
    print("For each candidate fundamental, the lowest harmonic order whose")
    print("tolerance window overlaps any band — higher is better, since")
    print("amplitude falls with harmonic order. Top windows:\n")
    results = []
    for khz in SW_SCAN_KHZ:
        mhz = khz / 1000.0
        first_hit, hit_band = None, None
        n = 1
        while n * mhz <= TOP_MHZ:
            f = n * mhz
            hit = band_hit(f * (1 - SW_TOL), f * (1 + SW_TOL))
            if hit:
                first_hit, hit_band = n, hit
                break
            n += 1
        results.append((khz, first_hit or 10**9, hit_band))
    results.sort(key=lambda r: -r[1])
    print("| Fundamental (kHz) | First in-band harmonic | Band |")
    print("|---|---|---|")
    for khz, n, band in results[:15]:
        n_str = "none ≤ 54 MHz" if n == 10**9 else f"{n}×"
        print(f"| {khz} | {n_str} | {band or '—'} |")
    best = results[0]
    print(f"\nBest candidate: **{best[0]} kHz** (first in-band harmonic: "
          f"{'none' if best[1] == 10**9 else str(best[1]) + '×'}).")
    print("Every candidate's low-order harmonics (the strong ones) can be")
    print("kept out of the low bands; no candidate keeps every harmonic")
    print("out of every band up to 6 m — ±3% windows close the gaps at")
    print("high orders. Containment (layout + zoning) carries the high")
    print("orders; placement carries the strong low ones.\n")


if __name__ == "__main__":
    print("## Computed clock plan (generated by clock_plan.py)\n")
    crystal_report()
    switcher_scan()
