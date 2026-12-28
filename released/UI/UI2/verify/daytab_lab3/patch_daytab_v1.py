#!/usr/bin/env python3
"""patch_daytab_v1.py (UI, 21 Oct 2026; kanban 6.2; ADR_DAYTAB_LAB3_V1): makes the staged dayone.py and dayone.js from the LANDED ones by
exact replacements, each of which must match ONCE; refuses another base (the sha16s below). Layout and features stay (the owner 13:35
Berlin): the face calls u2_lab3day.day_page; the page's words for the NEW values (BAND is not a fifth) and for lab_days' parts (not a SEAL).
USE: python3 -B patch_daytab_v1.py <ui2_20260817> <out dir>   -> <out>/code/u2_faces/dayone.py, <out>/static/dayone.js, their sha16s"""
import hashlib, os, sys

BASE = {'code/u2_faces/dayone.py': '576807baefd7077a', 'static/dayone.js': 'b32438e41d3499a2', 'code/u2_faces/l0b.py': '96276a84ca0b721f',
        'code/u2_server.py': '2baaee3cb2e190c2'}

SRV = [
    ('S1 the stale guard watches the Day tab module and its picks', """    for rel in ('u2_read.py', 'u2_server.py',
                'u2_faces/dayone.py',""",
     """    for rel in ('u2_read.py', 'u2_server.py', 'u2_lab3day.py', 'DAYTAB_OPENING_PICKS_V1.tsv',   # 6.2 (UI, 21 Oct 2026)
                'u2_faces/dayone.py',"""),
]

L0B = [
    ('P1 /l0b/ PARKED (LAB1 12:12:14Z Q1: kept, unrouted)', """ROUTES = [('/l0b/', l0b)]""",
     """# PARKED at the 6.2 landing (LAB1 12:12:14Z Q1, kept, unrouted): the Day tab reads lab_days; this page was the text layer 0B's
# ledger. Kept whole; to route it again: ROUTES = [('/l0b/', l0b)]
ROUTES = []"""),
]

PY = [
    ('F1 the Day tab reads lab_days',
     """def day_one(params):
    out = {'title': 'Day', '_face_js': '/static/dayone.js',
           '_sub': ('the layer 0B build only (V1.50 RIDER 3): the price is the build\\'s C13, the metrics under it are the '
                    'build\\'s, one band per scale group (RIDER 2); every value as stored, with its file and sha16')}
    out.update(R.l0b_day_page(params))
    return out""",
     """def day_one(params):
    # 6.2 (UI, 21 Oct 2026; the owner 13:27 to 13:36 Berlin): THE DAY TAB READS lab_days through the lab's own reader (lab3.days,
    # purpose 'check': every produced day), the new names of METRICS_V1 (lab3.catalog), the new values (X1, PCT, BAND, LAB): one module,
    # u2_lab3day.day_page (ADR_DAYTAB_LAB3_V1). The old reader R.l0b_day_page stays in u2_read, not routed (expand, then contract).
    import u2_lab3day as L3
    out = {'title': 'Day', '_face_js': '/static/dayone.js',
           '_sub': ('lab_days through lab3.days (every produced day): the price is C13 (or the PRICE bins), every value with its new '
                    'name (METRICS_V1), its part and sha16, as stored; one band per METRICS unit')}
    out.update(L3.day_page(params))
    return out"""),
]

JS = [
    ('J1 the sub line', """    else m.append(el('div', 'sub', 'the layer 0B build only (V1.50 RIDER 3): the price is C13, the metrics are the build\\'s, every ' +
                             'value as stored, with its file and sha16. Old runs off until the build carries the fires.'));""",
     """    else m.append(el('div', 'sub', p.sub_line || ('the layer 0B build only (V1.50 RIDER 3): the price is C13, the metrics are the build\\'s, every ' +
                             'value as stored, with its file and sha16. Old runs off until the build carries the fires.')));"""),
    ('J2 a lab_days day in the calendar', """          if (s) { c.title = 'final folder ' + (s.folder || '?') + ' (the newest sealed of ' + (s.versions || []).join(', ') + ') · ' + (s.manifest || 'no MANIFEST');""",
     """          if (s) { c.title = s.home === 'lab_days' ? (k + ' · lab_days ' + (s.folder || '')) : ('final folder ' + (s.folder || '?') + ' (the newest sealed of ' + (s.versions || []).join(', ') + ') · ' + (s.manifest || 'no MANIFEST'));"""),
    ('J3 the parts, not a SEAL', """        ((LG.n_in || {}).fold || '') + '\\n' + ((LG.verdicts || {}).fold || '') + '\\nfrom ' + (LG.from || '');""",
     """        ((LG.n_in || {}).fold || '') + '\\n' + ((LG.verdicts || {}).fold || '') + '\\nfrom ' + (LG.from || '');
      if (LG.source === 'lab_days') {     /* 6.2 (UI, 21 Oct 2026): lab_days has parts, not a SEAL: each part's index.json is written last */
        st.textContent = '';
        st.append(el('b', null, 'PARTS ' + (LG.parts || []).length), ' · folder ', el('b', null, vv(LG.folder) || '?'),
                  ' · coins ' + (vv(LG.roster) || []).length);
        st.title = 'lab_days ' + (LG.from || '') + '\\n' + (LG.parts || []).map(function (x) {
          return x.part + ' · ' + x.kind + ' · ' + x.codes + ' codes · ' + x.coins + ' coins · built ' + x.built_utc + ' · ' + x.sha16; }).join('\\n') +
          '\\n' + ((LG.seal || {}).why || '');
      }"""),
    ('J4 the parts link', """      lk.title = 'the day\\'s producers: their ledger lines, banners, verdicts and the read path (the ledger view, /l0b/)';""",
     """      lk.title = 'the day\\'s producers: their ledger lines, banners, verdicts and the read path (the ledger view, /l0b/)';
      if (LG.source === 'lab_days') { lk.textContent = 'the parts ↗'; lk.title = 'the day\\'s parts: each part\\'s index.json (part, kind, codes, coins, built, sha16), as JSON'; }"""),
    ('J5 a BAND is not a fifth', """  if (F.grades) {                 /* LIVE4, 12 Oct 2026""",
     """  if (F.band) {                   /* 6.2 (UI, 21 Oct 2026): the BAND p of lab_days (lab3.tb), as stored; the shade is the colour only */
    var bv = k == null ? null : (s.v || [])[k];
    if (bv == null) return { f: null, word: 'no row', why: 'no stored row at this minute', band: true };
    var bg = F.grades[k], bw = (F.grade_why || [])[k] || '';
    if (bg == null) return { f: null, word: bv === '' ? 'none: v empty' : '∅ ' + (bw || 'no band'), band: true, empty: bv === '',
                             why: (bv === '' ? 'v is empty: no band' : 'no band: ' + bw) + ' (' + (F.scale || '') + ')' };
    var ba = Math.abs(bg), sh = ba === 0 ? 1 : ba <= 6 ? 2 : ba <= 12 ? 3 : ba <= 18 ? 4 : 5;
    return { f: bg < 0 ? -sh : sh, word: (bg < 0 ? '−' : '') + ba, band: true,
             why: 'band ' + bg + ' (' + (F.scale || '') + '); its shade ' + sh + ' of 5 is the colour only' };
  }
  if (F.grades) {                 /* LIVE4, 12 Oct 2026"""),
    ('J6 the band lane', """  if (F.grades) return { runs: runs, label: 'fifth ' + wl,""",
     """  if (F.band) return { runs: runs, label: 'band ' + (F.window || '') + ' d', band: true,
    why: 'the BAND p of ' + F.key + ' (' + (F.scale || '') + '), as stored (' + (F.graded_by || '') + '); the darker, the higher\\nfrom ' + (F.read_from || '') };
  if (F.grades) return { runs: runs, label: 'fifth ' + wl,"""),
    ('J7 the band lane run words', """  runs.forEach(function (r) { r.why = 'fifth ' + r.f + ' of ' + F.key""",
     """  runs.forEach(function (r) { r.why = (F.band ? 'band shade ' : 'fifth ') + r.f + ' of ' + F.key"""),
    ('J8 the band hover', """function d0bFifthSay(s, k, q) {
  var F = (s || {}).fifths;
  var LS = s && s.levels_scale;""",
     """function d0bFifthSay(s, k, q) {
  var F = (s || {}).fifths;
  var LS = s && s.levels_scale;
  if (F && F.band) {              /* 6.2 (UI, 21 Oct 2026): the band, its PCT cut row as stored, and where both were read */
    var cu = F.pct || {}, cl = Object.keys(cu).map(function (x) { return x + ' ' + cu[x]; });
    return 'BAND of ' + F.key + ' on this coin: ' + q.word + ' (' + q.why + ')\\nv ' + (k == null ? 'no row' : (s.v || [])[k]) +
           '\\nits PCT cut row, window ' + (F.window || '') + ' d: ' + (cl.length ? cl.join(' · ') : 'none') +
           '\\nfrom ' + (F.read_from || '') + '\\ncuts from ' + (F.pct_from || '');
  }"""),
    ('J9 the band badge', """(all ? '' : 'fifth ') + q.word""", """(all ? '' : (q.band ? 'band ' : 'fifth ')) + q.word"""),
    ('J10 the band lane label', """fln = 'fifth ' + flo""", """fln = (fr.band ? 'band ' : 'fifth ') + flo"""),
    ('J12 the about panel: the catalog words', """    aboutHost.append(el('div', 'm', said(w.meaning) || pnameOf(it.p)));
    var what = said(w.what);
    aboutHost.append(el('p', null, what || ('no meaning to print: ' + ((w.what || {}).show || (w.what || {}).why || 'not in the payload'))));""",
     """    if (p.source === 'lab_days') {      /* 6.2 (UI, 21 Oct 2026): the code's own words, METRICS_V1 through lab3.catalog */
      aboutHost.append(el('div', 'm', it.nmean || it.code || ''));
      aboutHost.append(el('p', null, 'read it: ' + (it.note || '-')));
    } else {
    aboutHost.append(el('div', 'm', said(w.meaning) || pnameOf(it.p)));
    var what = said(w.what);
    aboutHost.append(el('p', null, what || ('no meaning to print: ' + ((w.what || {}).show || (w.what || {}).why || 'not in the payload'))));
    }"""),
    ('J13 the about table: code, may, never', """    var tru = el('tr'); tru.append(el('td', 'u', 'unit'), el('td', null, it.unit || '')); tb.append(tru);""",
     """    var tru = el('tr'); tru.append(el('td', 'u', 'unit'), el('td', null, it.unit || '')); tb.append(tru);
    if (p.source === 'lab_days') [['code', (it.code || '') + ' · part ' + (it.part || '')], ['may', it.use_may || ''], ['never', it.use_never || '']].forEach(function (q) {
      var trq = el('tr'); trq.append(el('td', 'u', q[0]), el('td', null, q[1])); tb.append(trq); });"""),
    ('J14 the note once', """    if (it.note) aboutHost.append(el('p', 'd0b-notep', 'Note: ' + it.note));""",
     """    if (it.note && p.source !== 'lab_days') aboutHost.append(el('p', 'd0b-notep', 'Note: ' + it.note));"""),
    ('J15 the window menu names bands', """U2C.dropdown(r2, { label: 'fifths', value: D0B_FW,""",
     """U2C.dropdown(r2, { label: p.source === 'lab_days' ? 'band window' : 'fifths', value: D0B_FW,"""),
    ('J11 the pin table head', """        { head: 'FIFTH (' + d0bFwLabel(D0B_FW).toUpperCase() + ')',""",
     """        { head: p.source === 'lab_days' ? 'BAND' : 'FIFTH (' + d0bFwLabel(D0B_FW).toUpperCase() + ')',"""),
]


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def patch(src, edits, what):
    for name, old, new in edits:
        n = src.count(old)
        if n != 1:
            raise SystemExit('%s %s: the text matches %d times, not once: refused' % (what, name, n))
        src = src.replace(old, new)
    return src


def main():
    ui2, out = sys.argv[1], sys.argv[2]
    for rel, edits in (('code/u2_faces/dayone.py', PY), ('static/dayone.js', JS), ('code/u2_faces/l0b.py', L0B), ('code/u2_server.py', SRV)):
        b = open(os.path.join(ui2, rel), 'rb').read()
        if sha16(b) != BASE[rel]:
            raise SystemExit('%s is %s, this patch is made for %s: refused' % (rel, sha16(b), BASE[rel]))
        new = patch(b.decode('utf-8'), edits, rel).encode('utf-8')
        dst = os.path.join(out, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst + '.tmp', 'wb') as f:
            f.write(new)
        os.replace(dst + '.tmp', dst)
        print('PATCHED %s %s -> %s (%d edits) %s' % (rel, BASE[rel], sha16(new), len(edits), dst), flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
