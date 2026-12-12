# -*- coding: utf-8 -*-
"""The pre-fab-order gate. Run this against a board before it goes to
JLCPCB/PCBWay/any fab house, and do not order until it prints ALL CLEAR.

Why this exists (2026-08-29): during the board 5/8 layout session, a
custom routing script introduced real shorts and clearance violations
that the script's own self-reported "success" count did not catch --
twice, with two different script versions. The lesson wasn't "write a
better script," it was "never trust the tool that made the board;
always re-check with an independent, authoritative source afterward."
This script IS that independent check, and it is meant to be run
after every layout change, not just once before ordering.

What it checks, and why each one is here:
  1. ERC on the schematic -- catches wiring mistakes before they ever
     reach copper.
  2. Netlist-vs-PCB node sync -- every schematic net must land on a
     real pad on the board; this catches PCB edits that drift out of
     sync with the schematic (a part moved/replaced on the PCB without
     a matching schematic change, or vice versa).
  3. KiCad's own DRC (the authoritative source -- not a custom script)
     -- split into HARD failures (electrical/manufacturing: shorts,
     clearance, holes, drill size, courtyard overlaps) which must be
     zero, and SOFT/cosmetic ones (silkscreen legibility) which are
     reported but don't block an order.
  4. Unconnected items must be zero -- a board is not ready to fab
     while any net is still missing a connection, full stop.
  5. The project's configured minimum clearance/hole/track rules are
     checked against JLCPCB's published capability floor, so a
     DRC-clean board in KiCad is also guaranteed physically
     manufacturable, not just internally consistent.

Usage:
    "C:/Program Files/KiCad/10.0/bin/python.exe" verify_board.py board5
    "C:/Program Files/KiCad/10.0/bin/python.exe" verify_board.py board8
"""
import json
import os
import re
import subprocess
import sys
import collections
import pcbnew

KICAD_CLI = r'C:/Program Files/KiCad/10.0/bin/kicad-cli.exe'
HERE = os.path.dirname(os.path.abspath(__file__))

BOARDS = {
    'board5': {
        'dir': os.path.join(HERE, 'board5-compute-carrier'),
        'sch': 'board5-compute-carrier.kicad_sch',
        'pcb': 'board5-compute-carrier.kicad_pcb',
    },
    'board8': {
        'dir': os.path.join(HERE, 'board8-power-supervisor'),
        'sch': 'board8-power-supervisor.kicad_sch',
        'pcb': 'board8-power-supervisor.kicad_pcb',
    },
}

# JLCPCB's published capability floor (standard service, not "advanced").
# The project's own board setup must be >= these or a KiCad-clean board
# could still be a fab-reject.
FAB_MIN_CLEARANCE_MM = 0.09
FAB_MIN_HOLE_MM = 0.15
FAB_MIN_TRACK_MM = 0.09

# DRC violation categories that MUST be zero before an order.
# tracks_crossing and track_dangling added 2026-08-29: the manual-routing
# session that motivated this file's own docstring rationale repeated
# itself one level down -- a scratch verification script's own hard-type
# set didn't include these two, so it reported "0 hard violations" on a
# board that actually had two real crossing-net shorts and a dangling
# stub. This file's "unknown type -> treat as HARD" fallback (see
# check_drc/main below) is what caught it instead of a human. Confirmed
# both are real electrical defects (a same-layer crossing between two
# different nets is a short; a dangling track end is an incomplete
# route) before promoting them out of the fallback and into this set.
HARD_TYPES = {
    'clearance', 'hole_clearance', 'shorting_items', 'zones_intersect',
    'drill_out_of_range', 'copper_edge_clearance', 'courtyards_overlap',
    'pth_inside_courtyard', 'connection_width', 'via_dangling',
    'isolated_copper', 'malformed_courtyard', 'track_width',
    'annular_width', 'silk_over_component', 'starved_thermal',
    'tracks_crossing', 'track_dangling',
}
# Reported but do not block an order -- cosmetic/readability only.
SOFT_TYPES = {
    'silk_edge_clearance', 'silk_overlap', 'silk_over_copper',
    'text_thickness', 'solder_mask_bridge',
}


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout, p.stderr


def check_erc(sch_path):
    out_path = sch_path + '.erc.json'
    rc, so, se = run([KICAD_CLI, 'sch', 'erc', '--output', out_path,
                      '--format', 'json', '--exit-code-violations',
                      sch_path])
    try:
        d = json.load(open(out_path, encoding='utf-8'))
    except Exception:
        return None, ['ERC did not produce a report -- treat as FAIL']
    errors = [v for v in d.get('violations', []) if v.get('severity') == 'error']
    return len(errors), [v['description'][:120] for v in errors[:20]]


def check_netlist_sync(sch_path, pcb_path):
    """Every schematic net must land on a real pad on the physical
    board -- catches a PCB edit that drifted out of sync with the
    schematic (or vice versa). Independent of DRC: this compares the
    SCHEMATIC's own netlist export against the PCB's actual pads, not
    the PCB against itself."""
    net_path = pcb_path + '.sync.net'
    rc, so, se = run([KICAD_CLI, 'sch', 'export', 'netlist',
                      '--output', net_path, sch_path])
    if rc != 0 or not os.path.exists(net_path):
        return None, ['could not export netlist from schematic: %s' % se[:200]]

    text = open(net_path, encoding='utf-8').read()
    # parse (net (code "n") (name "NET") (node (ref "R1") (pin "1") ...))
    nets = {}
    for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)\n\s*\)\n\s*\)',
                         text, re.S):
        name = m.group(1)
        if not name:
            continue
        pins = re.findall(r'\(node \(ref "([^"]+)"\)\s*\(pin "([^"]+)"',
                          m.group(2))
        if pins:
            nets[name] = pins

    b = pcbnew.LoadBoard(pcb_path)
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    problems = []
    for net, pins in nets.items():
        for ref, pin in pins:
            f = fps.get(ref)
            if f is None:
                problems.append('%s.%s [%s]: footprint missing from PCB' % (ref, pin, net))
                continue
            pads = [p for p in f.Pads() if p.GetNumber() == pin]
            if not pads:
                problems.append('%s.%s [%s]: pad missing from footprint' % (ref, pin, net))
            elif not all(p.GetNetname() == net for p in pads):
                got = pads[0].GetNetname()
                problems.append('%s.%s: schematic says [%s], board has [%s]'
                                % (ref, pin, net, got))
    return len(problems), problems[:20]


def check_fab_capability(pcb_path):
    """The project's configured minimum clearance/hole/track rules must
    be AT LEAST as strict as the fab's real capability floor, so a
    DRC-clean board in KiCad is also guaranteed manufacturable, not
    just internally consistent."""
    b = pcbnew.LoadBoard(pcb_path)
    ds = b.GetDesignSettings()
    problems = []
    min_clear_mm = ds.m_MinClearance / 1e6
    min_hole_mm = ds.m_MinThroughDrill / 1e6
    min_track_mm = ds.m_TrackMinWidth / 1e6
    if min_clear_mm < FAB_MIN_CLEARANCE_MM:
        problems.append('board min clearance %.3fmm < fab floor %.3fmm'
                        % (min_clear_mm, FAB_MIN_CLEARANCE_MM))
    if min_hole_mm < FAB_MIN_HOLE_MM:
        problems.append('board min hole %.3fmm < fab floor %.3fmm'
                        % (min_hole_mm, FAB_MIN_HOLE_MM))
    if min_track_mm < FAB_MIN_TRACK_MM:
        problems.append('board min track %.3fmm < fab floor %.3fmm'
                        % (min_track_mm, FAB_MIN_TRACK_MM))
    return problems


def check_drc(pcb_path):
    out_path = pcb_path + '.drc.json'
    run([KICAD_CLI, 'pcb', 'drc', '--output', out_path, '--format', 'json',
         pcb_path])
    d = json.load(open(out_path, encoding='utf-8'))
    counts = collections.Counter(v['type'] for v in d.get('violations', []))
    hard = [v for v in d.get('violations', []) if v['type'] in HARD_TYPES]
    unknown = [v for v in d.get('violations', [])
               if v['type'] not in HARD_TYPES and v['type'] not in SOFT_TYPES]
    unconnected = len(d.get('unconnected_items', []))
    return counts, hard, unknown, unconnected


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in BOARDS:
        print('usage: verify_board.py <%s>' % '|'.join(BOARDS))
        sys.exit(2)
    b = BOARDS[sys.argv[1]]
    sch = os.path.join(b['dir'], b['sch'])
    pcb = os.path.join(b['dir'], b['pcb'])

    print('=' * 60)
    print('PRE-FAB-ORDER GATE:', sys.argv[1])
    print('=' * 60)

    ok = True

    print('\n[1/5] ERC (schematic)...')
    n_err, samples = check_erc(sch)
    if n_err is None:
        print('  FAIL: could not run ERC')
        ok = False
    elif n_err > 0:
        print('  FAIL:', n_err, 'ERC error(s)')
        for s in samples:
            print('    -', s)
        ok = False
    else:
        print('  clean')

    print('\n[2/5] Netlist-to-board sync (schematic nets vs. real PCB pads)...')
    n_prob, samples = check_netlist_sync(sch, pcb)
    if n_prob is None:
        print('  FAIL: could not run the sync check')
        for s in samples:
            print('    -', s)
        ok = False
    elif n_prob > 0:
        print('  FAIL:', n_prob, 'net/pad mismatch(es)')
        for s in samples:
            print('    -', s)
        ok = False
    else:
        print('  clean -- every schematic net lands on a real pad')

    print('\n[3/5] Fab capability floor (JLCPCB standard-service minimums)...')
    fab_problems = check_fab_capability(pcb)
    if fab_problems:
        print('  FAIL:')
        for p in fab_problems:
            print('    -', p)
        ok = False
    else:
        print('  project rules meet or exceed the fab floor')

    print('\n[4/5] DRC (PCB)...')
    counts, hard, unknown, unconnected = check_drc(pcb)
    print('  violation counts:', dict(counts))
    if hard:
        print('  FAIL:', len(hard), 'hard (electrical/manufacturing) violation(s):')
        for v in hard[:20]:
            print('    -', v['type'], '|', v['description'][:100])
        ok = False
    if unknown:
        print('  WARNING: unrecognized violation type(s), treating as HARD until reviewed:')
        for v in unknown[:20]:
            print('    -', v['type'], '|', v['description'][:100])
        ok = False
    if not hard and not unknown:
        print('  zero hard violations')
    soft_total = sum(n for t, n in counts.items() if t in SOFT_TYPES)
    if soft_total:
        print('  (%d cosmetic/silk violation(s) -- not blocking, clean up before final Gerbers)' % soft_total)

    print('\n[5/5] Unconnected items (must be zero to order)...')
    if unconnected > 0:
        print('  FAIL:', unconnected, 'unconnected connection(s) -- board is not fully routed')
        ok = False
    else:
        print('  zero -- fully routed')

    print('\n' + '=' * 60)
    if ok:
        print('ALL CLEAR -- safe to generate Gerbers and order', sys.argv[1])
    else:
        print('NOT READY -- fix the above before ordering', sys.argv[1])
    print('=' * 60)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
