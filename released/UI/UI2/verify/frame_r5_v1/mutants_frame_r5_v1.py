#!/usr/bin/env python3
"""mutants_frame_r5_v1.py (UI seat, 31 Oct 2026; UI2 V2.24): planted bugs in u2.js's frame builders; each must make test_frame_r5_v1.js fail.
USE: python3 -B mutants_frame_r5_v1.py <node> <test> <u2.js> <work>"""
import os, subprocess, sys
M = [
 ('code name as head', "return n&&n!==k?n:(n||'field')", "return k"),
 ('number on any number', "num=vals.length&&vals.every(function(cv)", "num=vals.length&&vals.some(function(cv)"),
 ('wrapped not unwrapped for the kind', "var u=(cv&&typeof cv==='object')?cv.v:cv;", "var u=cv;"),
 ('a record printed raw', "o[c]=isRec(cv)?'(record)':cv===undefined?null:cv", "o[c]=cv===undefined?null:cv"),
 ('missing as blank', "o[c]=isRec(cv)?'(record)':cv===undefined?null:cv", "o[c]=isRec(cv)?'(record)':cv===undefined?'':cv"),
 ('read_from dropped', "return {read_from:from||'',maxH:0,", "return {read_from:'',maxH:0,"),
 ('a record cell not drawn', "return isRec(cv)?rend(c,cv):null", "return null"),
 ('null field drawn', "value:x==null?null:'(drawn)'", "value:'(drawn)'"),
]
def main():
    node, test, src, work = sys.argv[1:5]; os.makedirs(work, exist_ok=True)
    base = open(src, encoding='utf-8').read(); alive = 0
    for i, (name, old, new) in enumerate(M):
        if base.count(old) != 1: print('STOP mutant %r: its line is found %d times' % (name, base.count(old))); return 2
        p = os.path.join(work, 'mutant_%02d_u2.js' % i); open(p, 'w', encoding='utf-8').write(base.replace(old, new))
        caught = subprocess.run([node, test, p], capture_output=True, text=True).returncode != 0; alive += not caught
        print('%s mutant: %s' % ('CAUGHT' if caught else 'ALIVE ', name))
    ctl = subprocess.run([node, test, src], capture_output=True, text=True).returncode == 0
    print('MUTANTS caught %d of %d; control (the real page frame) %s' % (len(M) - alive, len(M), 'PASS' if ctl else 'FAIL'))
    return 0 if alive == 0 and ctl else 1
if __name__ == '__main__':
    sys.exit(main())
