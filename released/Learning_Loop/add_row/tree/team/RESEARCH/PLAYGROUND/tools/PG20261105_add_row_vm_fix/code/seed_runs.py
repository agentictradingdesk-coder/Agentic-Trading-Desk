"""seed_runs: join the POSTMORTEMS, PROBLEMS and LEARNINGS_PROPOSED rows of every alarm run into one SEED file each, with the run named.
Rebuildable, nothing typed, nothing inferred. Writes the whole file (twin first).

Usage: python3 seed_runs.py <ALARM_DESIGN/runs folder> <PROCESS/2_ALARMS folder>
"""
import glob, os, shutil, sys, time


def main():
    runs, out = sys.argv[1], sys.argv[2]
    for name in ('POSTMORTEMS', 'PROBLEMS', 'LEARNINGS_PROPOSED'):
        rows, head = [], None
        for p in sorted(glob.glob(os.path.join(runs, '*', 'registers', name + '.tsv'))):
            run = p.split(os.sep)[-3]
            with open(p, errors='replace') as f:
                lines = f.read().splitlines()
            if not lines:
                continue
            head = head or lines[0]
            rows += [run + '\t' + l for l in lines[1:] if l.strip() and l != lines[0]]
        dest = os.path.join(out, f'SEED_{name}.tsv')
        if os.path.exists(dest):
            shutil.copy2(dest, dest + '.pre_' + time.strftime('%Y%m%dT%H%M%SZ', time.gmtime()))
        with open(dest, 'w') as f:
            f.write('run\t' + (head or '') + '\n' + ''.join(r + '\n' for r in rows))
        print(name, len(rows))


if __name__ == '__main__':
    main()
