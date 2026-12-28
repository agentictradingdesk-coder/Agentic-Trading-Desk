#!/usr/bin/env python3
"""mutants of hl_live_day_v1 (QUANT 2026-10-28): each is a planted bug; the tests must FAIL on every one. Copies the home (code, settings,
tests) to a temp folder, applies one text change to hl_live_day_v1.py, runs the tests there (HL_LIVE_TOOLS points the copy at the real
HL modules). Run: python3 -B tests/mutants_hl_live_day_v1.py"""
import os, shutil, subprocess, sys, tempfile
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = [('locked range ignored', "        if int(lo) <= int(t) <= int(hi):\n            raise Refused('LOCKED", "        if False:\n            raise Refused('LOCKED"),
     ('locked edges open', "        if int(lo) <= int(t) <= int(hi):\n            raise Refused('LOCKED", "        if int(lo) < int(t) < int(hi):\n            raise Refused('LOCKED"),
     ('calendar check off', "        dt.date(int(t[:4]), int(t[4:6]), int(t[6:]))\n    except ValueError:", "        pass\n    except ValueError:"),
     ('research stores not checked', "        if _under(p, b) or _under(b, p):\n            raise Refused('RESEARCH_STORE", "        if False:\n            raise Refused('RESEARCH_STORE"),
     ('folder holding a research store allowed', "        if _under(p, b) or _under(b, p):\n            raise Refused('RESEARCH_STORE", "        if _under(p, b):\n            raise Refused('RESEARCH_STORE"),
     ('test root itself allowed', "and p != Path(t).resolve() for t", "for t"),
     ('read keeps the research purpose', "purpose='live', root=root if", "purpose=purpose, root=root if"),
     ('read skips the day rule', "        check_live_day(day, S)\n        return orig_read", "        return orig_read"),
     ('read default root = research', "root=root if root is not None else S['cols_root']", "root=root if root is not None else '/OUT'"),
     ('preflight gate ignored', "        gate_run(S)\n        return True", "        return True"),
     ('preflight raw not checked', "        if not Path(raw_root).is_dir():\n            raise Refused('NO_RAW", "        if False:\n            raise Refused('NO_RAW"),
     ('preflight cols root not checked', "        check_root(out_root, S, 'cols')\n", ""),
     ('preflight decoder not checked', "        if not shutil.which(HN.LZ4):", "        if False:"),
     ('output existing allowed', "        if out.exists():\n            raise FileExistsError('output", "        if False:\n            raise FileExistsError('output"),
     ('output in cols allowed', "if cols is not None and (_under(out, cols) or _under(cols, out)):", "if False:"),
     ('store FORMAT not required', "if not (root / 'FORMAT.json').is_file():", "if False:"),
     ('store takes non HL', "            if family not in HL_FAMILIES:\n                raise ValueError('not an HL family')", "            if False:\n                raise ValueError('not an HL family')"),
     ('store overwrites a part', "            if part.exists():\n                raise FileExistsError('preserve", "            if False:\n                raise FileExistsError('preserve"),
     ('store root not checked', "        root = Path(root)\n        check_root(root, S, 'store')\n", "        root = Path(root)\n"),
     ('not restored on error', "    try:\n        for (k, n), f in plan.items():\n            setattr(mods[k], n, f)\n        yield plan\n    finally:\n        for m, n, f in saved:\n            setattr(m, n, f)",
      "    for (k, n), f in plan.items():\n        setattr(mods[k], n, f)\n    yield plan\n    for m, n, f in saved:\n        setattr(m, n, f)"),
     ('never restored', "    finally:\n        for m, n, f in saved:\n            setattr(m, n, f)", "    finally:\n        pass"),
     ('D day rule not swapped', "('D', 'check_day'): check_day, ", ""),
     ('store rule not swapped', ", ('SP', 'preflight'): store_preflight,", ","),
     ('next hour 0 ignored', "if (miss or nxt) and not allow_holes:", "if miss and not allow_holes:"),
     ('raw always allowed', "if (miss or nxt) and not allow_holes:", "if False:"),
     ('raw hour 23 not checked', "for h in range(24) if not", "for h in range(23) if not"),
     ('stale converter accepted', "        if m.get('code_sha16') != want_code:", "        if False:"),
     ('open tail accepted', "        if m.get('tail_complete') is not True:", "        if False:"),
     ('D-1 never converted', "for d, ok_raw in ((prev, not pm), (day, True)):", "for d, ok_raw in ((day, True),):"),
     ('always reconvert', "if state != 'OK' and ok_raw:", "if ok_raw:"),
     ('existing day rebuilt', "if len(have) == len(HL_FAMILIES) and not rebuild:", "if False:"),
     ('partial day overwritten', "    if have and not rebuild:\n        raise Partial", "    if False:\n        raise Partial"),
     ('rebuild deletes instead of aside', "os.rename(ddir / name, aside / name); receipt", "(shutil.rmtree(ddir / name) if (ddir / name).is_dir() else os.remove(ddir / name)); receipt"),
     ('workers not from settings', "workers=S['workers']", "workers=4"),
     ('producers cut', "producers=list(S['producers'])", "producers=list(S['producers'])[:4]"),
     ('status BUILT always', "status='BUILT' if all(parts.values()) else 'INCOMPLETE'", "status='BUILT'"),
     ('store root not checked in run', "    check_root(store, S, 'store'); check_root(runs, S, 'runs')\n", "    check_root(runs, S, 'runs')\n"),
     ('cols root not checked in run', "    if convert:\n        check_root(cols, S, 'cols')\n", ""),
     ('NaN differs from NaN', "same = (xf == yf) | (np.isnan(xf) & np.isnan(yf))", "same = (xf == yf)"),
     ('compare skips the Q01 word', "'w' if code.endswith('.Q01') else 'v'", "'v'"),
     ('compare ignores codes only in ref', "same_set = not fam['only_test'] and not fam['only_ref']", "same_set = not fam['only_test']"),
     ('compare ignores coins', " and not fam['coins_only_test'] and not fam['coins_only_ref']", ""),
     ('init overwrites another FORMAT', "    elif fmt.read_bytes() != Path(S['format_from']).read_bytes():\n        raise Refused", "    elif False:\n        raise Refused"),
     ('main WAIT exit 0', "print(str(e)); return 4", "print(str(e)); return 0"),
     ('shift ignores the sign', "dt.timedelta(days=n)", "dt.timedelta(days=abs(n))"),
     ('release drift stops the build', "        try:\n            return dict(orig_check(), live_edition='RELEASE_IDENTITY_OK')\n        except Exception as e:", "        try:\n            return dict(orig_check(), live_edition='RELEASE_IDENTITY_OK')\n        except ZeroDivisionError as e:"),
     ('day release not swapped', ", ('D', 'check_release'): release_check}", "}"),
     ('period release not swapped', "            ('P', 'check'): release_check, ", "            "),
     ('receipt drops the release record', "release=period.get('release'), seconds", "seconds"),
     ('a value vs a reason counted as relabel', "if all('' not in k.split(' -> ') and", "if all("),
     ('relabel counted equal', "fam['equal'] = fam['values_equal'] and not fam['relabel'] and", "fam['equal'] = fam['values_equal'] and"),
     ('values_equal ignores differences', "fam['values_equal'] = not fam['differ'] and same_set", "fam['values_equal'] = same_set"),
     ('lab coins only from D', "    for i in range(back + 1):", "    for i in range(1):"),
     ('roster allows duplicates', "if not coins or len(set(coins)) != len(coins):", "if not coins:"),
     ('LAB_PART ignored', "    if coins is None and S['coins'] == 'LAB_PART':", "    if False:"),
     ('roster folder not passed', "coins=selection, rosters=rosters, out=out,", "coins=selection, rosters=None, out=out,"),
     ('relabel pairs from the wrong side', "pairs = Counter((name(wx, a), name(wy, b))", "pairs = Counter((name(wy, b), name(wx, a))")]
killed = 0
for name, a, b in M:
    d = tempfile.mkdtemp(prefix='hl_live_mut_', dir=os.environ.get('TMPDIR'))
    for sub in ('tests', 'settings'):
        shutil.copytree(os.path.join(HOME, sub), os.path.join(d, sub), ignore=shutil.ignore_patterns('*.pre_QUANT_*', '__pycache__'))
    src = open(os.path.join(HOME, 'hl_live_day_v1.py')).read()
    if src.count(a) != 1:
        print('MUTANT NOT APPLIED %s (%d matches)' % (name, src.count(a))); continue
    open(os.path.join(d, 'hl_live_day_v1.py'), 'w').write(src.replace(a, b))
    env = dict(os.environ, HL_LIVE_TOOLS=os.path.dirname(HOME), PYTHONDONTWRITEBYTECODE='1')
    r = subprocess.run([sys.executable, '-B', os.path.join(d, 'tests', 'test_hl_live_day_v1.py')], env=env, capture_output=True, text=True)
    k = r.returncode != 0; killed += k
    print('%s %s (%s)' % ('KILLED' if k else 'SURVIVED', name, [l for l in r.stdout.splitlines() if l.startswith('FAIL')][:1]))
    shutil.rmtree(d, ignore_errors=True)
print('%d/%d mutants killed' % (killed, len(M)))
sys.exit(0 if killed == len(M) else 1)
