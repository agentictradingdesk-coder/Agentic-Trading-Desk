#!/usr/bin/env python3
"""mutants_table_v4.py (UI seat, 31 Oct 2026; UI2 V2.23: v3's 19 + 2; V2.22: mutants_table_v2.py's 13 + 6 for the options of the remaining tabs):
planted bugs in the kit's one table; each must make test_table_v4.js fail. Writes each mutant into <work folder> (a copy of u2chart.js), never into the kit.
USE: python3 -B mutants_table_v4.py <node> <test_table_v4.js> <static/u2chart.js> <work folder>   (exit 0 = every mutant caught)"""
import os, subprocess, sys

M = [
 ('no U+2212 minus', "    if (text.charAt(0) === '-') text = '\\u2212' + text.slice(1);\n", ''),
 ('a word sorts as 0', "  if (isWord(raw)) return { word: raw, sortv: null };", "  if (isWord(raw)) return { word: raw, sortv: 0 };"),
 ('missing field without its name', "show: 'NO-FIELD<' + col.key + '>', ", ''),
 ('provenance only the table', "var from = (raw && typeof raw === 'object' && raw.read_from) || (row && row.read_from) || tableFrom || '';", "var from = tableFrom || '';"),
 ('code name accepted', "    else if (c.name === c.key && /[._:]/.test(c.key)) why = 'the column ' + c.key + ' shows its code name, not a plain name';\n", ''),
 ('footer word counts dropped', "  if (wl) foot.push(wl);\n", ''),
 ('text in a number column not refused', "    if (!isFinite(n) || String(v).trim() === '') {", "    if (false) {"),
 ('unit dropped from head', "  return { heads: cols.map(function (c) { return c.name + (c.unit ? ' (' + c.unit + ')' : ''); }),", "  return { heads: cols.map(function (c) { return c.name; }),"),
 ('null shown as empty text', "  if (v == null || v === '' || (typeof v === 'number' && v !== v)) {", "  if (v === undefined) {"),
 ('tone not drawn', "        if (x.tone) { td.style.color = TABLE_TONES[x.tone][0]; td.style.fontWeight = TABLE_TONES[x.tone][1]; }\n", ''),
 ('order ignored', "  if (col.order) {                                   /* V2.17", "  if (false) {                                   /* V2.17"),
 ('row class dropped', "    if (o.rowClass) { var rcl = o.rowClass(r); if (rcl) line.className = rcl; }\n", ''),
 ('row title dropped', "    if (o.rowTitle) { var rtt = o.rowTitle(r); if (rtt) line.title = rtt; }\n", ''),
 ('node not drawn', "          if (nd) { td.append(nd); td.title = x.title; return; }", "          if (false) { td.append(nd); td.title = x.title; return; }"),
 ('cell class dropped', "        if (c.cell_class) { var ccl = c.cell_class(mr.row); if (ccl) td.className = (td.className ? td.className + ' ' : '') + ccl; }\n", ''),
 ('cell ref not called', "        if (spec.cell_ref) spec.cell_ref(td, mr.row, c.key);    /* after", "        if (false) spec.cell_ref(td, mr.row, c.key);    /* after"),
 ('cell ref before the drawing', "        drawCell(td, mr);\n        if (spec.cell_ref) spec.cell_ref(td, mr.row, c.key);", "        if (spec.cell_ref) spec.cell_ref(td, mr.row, c.key);\n        drawCell(td, mr);"),
 ('head title dropped', "      title: c.head_title || null,\n", ''),
 ('row click ignores the link rule', "if (tg === 'SELECT' || tg === 'BUTTON' || tg === 'A' || tg === 'INPUT') return;", "if (false) return;"),
 ('row click not passed', "    rowClick: spec.on_row ? function (mr, ev) { spec.on_row(mr.row, ev); } : null,\n", ''),
 ('group spans not checked', "    if (gsum === (o.cols || []).length) {", "    if (true) {"),
]


def main():
    node, test, kit, work = sys.argv[1:5]
    os.makedirs(work, exist_ok=True)
    base = open(kit, encoding='utf-8').read()
    alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1:
            print('STOP mutant %r: its line is found %d times' % (name, base.count(old)))
            return 2
        p = os.path.join(work, 'mutant_%02d_u2chart.js' % i)
        open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0
        alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, kit], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real kit) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1


if __name__ == '__main__':
    sys.exit(main())
