"""Planted cases of lab owner ruling 3 (the shell's brace list), judged by the tool's own search_file. Prints each case that
is not as wanted, then the count. Writes only in a temporary folder of its own.

usage: testlab/.venv/bin/python testlab/tools/tidy_drive_paths/proof/brace_cases.py
"""
import importlib.util
import os
import sys
import tempfile

sys.dont_write_bytecode = True
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src", "tidy_drive.py")
R, U, NO = "READER", "UNSURE", ""
MANY = ",".join(f"n{i}" for i in range(70))
CASES = [
    (R, "ls @/drive/lab/{look,see}"),
    (R, "ls @/drive/lab/{see,look}"),
    (R, "ls @/drive/lab/{look,see}/x"),
    (R, "ls @/drive/lab/{see,look/x}"),
    (R, "ls @/drive/{lab,other}/look/x"),
    (R, "ls @/drive/{other,lab/look}/x"),
    (R, "ls @/{drive,d}/{other,lab}/{see,look}"),
    (R, "B=@/drive/lab\nls $B/{see,look}"),
    (R, "B=@/drive/lab\nls \"$B\"/{see,look}/x"),
    (R, "B=@/drive/lab\nls ${B}/{see,look}"),
    (R, "B=@/drive\nls $B/{other,lab}/look"),
    (R, "A=lab\nls @/drive/{$A,x}/look"),
    (R, "A=lab\nls @/drive/{${A},x}/look"),
    (R, "ls @/drive/lab/{,old/}look"),
    (R, "ls {@/drive/lab/look,@/drive/other}"),
    (R, "ls @/drive/lab/look{,_v2}"),
    (R, "ls @/drive/lab/{look,$(cmd)}"),
    (R, "ls @/drive/lab/{$(cmd),look}"),
    (R, "\\path{@/drive/lab/look,x}"),
    (R, "{path:@/drive/lab/look,n:3}"),
    (R, "f(){ x=1;ls @/drive/lab/{look,see};}"),
    (R, "ls @/way/{see,look}/x"),
    (NO, "ls @/drive/other/{look,see}"),
    (NO, "ls @/drive/{other,old}/look"),
    (NO, "ls @/drive/lab/{look,see}_v2"),
    (NO, "ls @/drive/lab/my{look,see}"),
    (NO, "ls @/drive/lab/look{_a,_b}"),
    (NO, "ls @/drive/lab/{look2,see}"),
    (NO, "x={look,see}"),
    (NO, "function(){return{a:{b:1,look,c:{d,e}},f}}"),
    (NO, "ls {look,see}/x"),
    (U, "cd @/drive/lab\nls {look,see}/x"),
    (U, "cd @/drive/lab\nfor x in {look,see}; do ls $x; done"),
    (U, "ls @/drive/{lab}/look"),
    (U, "ls @/drive/lab/{look,{see,x}}"),
    (U, "ls @/drive/lab/{{see,look},x}"),
    (U, "ls @/drive/{lab,{a,b}}/look"),
    (NO, "ls @/drive/other/{look,{see,x}}"),
    (U, f"ls @/drive/lab/{{look,{MANY}}}"),
    (U, f"ls @/drive/{{lab,{MANY}}}/look"),
    (NO, f"ls @/drive/other/{{look,{MANY}}}"),
    (NO, f"ls @/drive/lab/{{look,{MANY}}}_v2"),
    *[(R, "#" * n + "\nls @/drive/lab/{see" + ",s" * 30 + ",look,a}/x" + "\n#" * 4000)      # over a window edge
      for n in (*range(1_995_700, 1_995_920, 20), *range(1_999_800, 2_000_010, 20))],
    (R, "ls @/drive/lab/{see,My\\ Folder}/x"),
    (R, "ls @/drive/{see,My\\ Drive}/look"),
]


def main():
    spec = importlib.util.spec_from_file_location("tidy_drive_under_proof", SRC)
    if not (spec and spec.loader):
        raise SystemExit(f"cannot load {SRC}")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    wrong = 0
    with tempfile.TemporaryDirectory() as t:
        top = os.path.realpath(t)
        asked = [f"{top}/drive/lab/look", f"{top}/drive/lab/My Folder", f"{top}/drive/My Drive/look"]
        for d in [*asked, f"{top}/drive/other/look", f"{top}/code"]:
            os.makedirs(d)
        os.symlink(f"{top}/drive/lab", f"{top}/way")
        for n, (want, text) in enumerate(CASES):
            fp = f"{top}/code/case{n}.sh"
            with open(fp, "w", encoding="utf-8") as fh:
                fh.write(text.replace("@", top) + "\n")
            p = asked[1] if "Folder" in text else asked[2] if "Drive" in text else asked[0]
            finder = tool.PathFinder([p], [f"{top}/drive"])
            got = tool.search_file(finder, f"{top}/code", fp, tool.CODE_MAX_BYTES, lambda: False)
            kind = got[0][0][1] if got[0] else ""
            if kind != want:
                wrong += 1
                print(f"WRONG case {n}: {text[:120]!r} gives {kind or 'nothing'}, wanted {want or 'nothing'} {got[2]}")
    print(f"{len(CASES) - wrong} of {len(CASES)} cases as wanted")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
