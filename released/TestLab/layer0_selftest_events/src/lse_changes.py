"""Changes (L1): the list of (old text, new text) for the self-test part of a run_day file, and the function that applies it. Pure text.

Sources: ASK.md (design, changes A to F), rulings 1 and 2 (D7 with conditions a and b, change H), decisions.toml. Every wait that gives up
leaves a note, <file>.never, with the event that never came; heard() makes the test of that run fail and say it.
"""

OPENS = "the selftest (fake tools, planted roots)"  # the comment line that opens the self-test part
LIMIT = "@WAIT_LIMIT_S@"  # stands for wait_limit_s in the new texts

# ---- the stand-in pools (FAKE_DB)
POOL_WAIT = (
    r'''def main():
    global EDITIONS
''',
    r'''def wait_event(there, event, f):                                    # wait for an event, at most the limit; then a note that names it, and go on
    import time
    t0 = time.time()
    while not there():
        if time.time() - t0 > @WAIT_LIMIT_S@:
            open(f + '.never', 'w').write(event + '\n')
            return
        time.sleep(0.1)


def filled(f, text=''):
    return os.path.isfile(f) and os.path.getsize(f) > 0 and text in open(f, errors='replace').read()


def main():
    global EDITIONS
''',
)
POOL_1 = (  # D7: the second pool has looked at its early file before the first one ends
    r'''            if os.environ.get('FAKE_POOL1_SLOW'):
                import time
                time.sleep(float(os.environ['FAKE_POOL1_SLOW']))
''',
    r'''            if os.environ.get('FAKE_POOL1_WAIT'):                                          # it ends after the second pool has started
                wait_event(lambda: filled(day + '/ARGS_second_early.txt'), 'the start of the second pool beside the first', os.environ['FAKE_POOL1_WAIT'])
            elif os.environ.get('FAKE_POOL1_SLOW'):
                import time
                time.sleep(float(os.environ['FAKE_POOL1_SLOW']))
''',
)
POOL_2 = (  # change B, and change H after it
    r'''        if sp == 'second' and os.environ.get('FAKE_POOL2_SLOW'):                         # edition 12 (O): a second pool that takes its time
            import time
            time.sleep(float(os.environ['FAKE_POOL2_SLOW']))
''',
    r'''        if sp == 'second' and os.environ.get('FAKE_ENGINE_MARK'):                        # edition 12 (O): it ends after the engine has started
            wait_event(lambda: os.path.exists(os.environ['FAKE_ENGINE_MARK']), 'the start of the stand-in engine', os.environ['FAKE_ENGINE_MARK'])
        elif sp == 'second' and os.environ.get('FAKE_POOL2_SLOW'):                       # a second pool that takes its time
            import time
            time.sleep(float(os.environ['FAKE_POOL2_SLOW']))
        if sp == 'second' and os.environ.get('FAKE_POOL2_LOG'):                          # and ends after the run has seen the first pool end
            wait_event(lambda: filled(os.environ['FAKE_POOL2_LOG'], 'SPLIT LAYER 0 '), 'the log line SPLIT LAYER 0 (the first pool ended)',
                       os.environ['FAKE_POOL2_LOG'])
''',
)

# ---- the stand-in engine (FAKE_ENG8): changes A and F
ENGINE_MARK = (
    r'''    sealed_at_start = os.path.exists(os.path.join(ov, 'SEAL_%s.tsv' % D)); t0 = time.time()
''',
    r'''    sealed_at_start = os.path.exists(os.path.join(ov, 'SEAL_%s.tsv' % D)); t0 = time.time()
    if os.environ.get('FAKE_ENGINE_MARK'):                                         # only now may the second pool seal the day
        open(os.environ['FAKE_ENGINE_MARK'], 'w').write('started\n')
''',
)
ENGINE_LIMIT = (
    r'''        if time.time() - t0 > 60:
            print('FAIL L0B_SEAL %s' % ov); sys.exit(3)
''',
    r'''        if time.time() - t0 > @WAIT_LIMIT_S@:
            print('FAIL L0B_SEAL %s' % ov); sys.exit(3)
''',
)

# ---- one test line that knows the notes
HEARD = (
    r'''def v8_units(t, c, D, A, lg, ok):
''',
    r'''def heard(files, mark, name, good):
    """one test line: when a wait gave up (its note <file>.never), or the run ended without the mark, the test fails and names the event"""
    no = [open(f + '.never').read().strip() for f in files if os.path.isfile(f + '.never')]
    if mark and not no and not os.path.isfile(mark):
        no = ['the start of the stand-in engine']
    return (name + ('; never came: ' + '; '.join(no) if no else ''), good and not no)


def v8_units(t, c, D, A, lg, ok):
''',
)

# ---- editions 12 and 15, first test
E12_SET = (
    r'''        os.environ['FAKE_POOL2_SLOW'] = '2'
        try:
            o = t + '/o12'
''',
    r'''        mark12 = t + '/engine_mark_12'; os.environ['FAKE_ENGINE_MARK'] = mark12
        try:
            o = t + '/o12'
''',
)
E12_POP = (
    r'''            os.environ.pop('FAKE_POOL2_SLOW', None)
        x = lg(o); v = o + '/l05/%s_htov' % D;''',
    r'''            os.environ.pop('FAKE_ENGINE_MARK', None)
        x = lg(o); v = o + '/l05/%s_htov' % D;''',
)
E15_SET = (
    r'''        os.environ['FAKE_POOL1_SLOW'] = '1.5'; os.environ['FAKE_POOL2_SLOW'] = '3'                   # edition 15 (Y)
''',
    r'''        mark15 = t + '/engine_mark_15'; pool15 = t + '/pool1_15'                                     # edition 15 (Y)
        os.environ['FAKE_POOL1_SLOW'] = '1.5'                                            # set: the first pool writes its record early
        os.environ['FAKE_POOL1_WAIT'] = pool15; os.environ['FAKE_ENGINE_MARK'] = mark15
''',
)
E15_POP = (
    r'''            os.environ.pop('FAKE_POOL1_SLOW', None); os.environ.pop('FAKE_POOL2_SLOW', None)
        x = lg(o); tday15 =''',
    r'''            for k in ('FAKE_POOL1_SLOW', 'FAKE_POOL1_WAIT', 'FAKE_ENGINE_MARK'):
                os.environ.pop(k, None)
        x = lg(o); tday15 =''',
)

# ---- editions 17, 18 and 22: the GO by the event (changes C, D, E) and change H
GATE_RUN = (
    r'''        def gate_run(o, nm, gate, write_after, text, gate_s=None):
            if write_after is not None:
                _th.Timer(write_after, lambda: W(gate, text)).start()
            os.environ['FAKE_POOL1_SLOW'] = '1.5'; os.environ['FAKE_POOL2_SLOW'] = '3'
''',
    r'''        def go_when(o, gate, line, after, text):
            """a thread writes text in the gate file, after s after the run's log holds line; -> the call that ends and joins it. The run ended
            without the line: a note names it; the limit ran out: the note, and STOP in the gate file, so that the gate ends the run"""
            over = _th.Event(); log = o + '/RUN.log'; t0 = time.time()

            def watch():
                while True:
                    ended = over.is_set(); late = time.time() - t0 > @WAIT_LIMIT_S@      # before the log is read: its last line counts
                    if os.path.isfile(log) and line in open(log, errors='replace').read():
                        break
                    if ended or late:
                        W(gate + '.never', 'the log line "%s"\n' % line)
                        if not ended:
                            W(gate, 'STOP the awaited line never came: %s\n' % line)
                        return
                    over.wait(0.2)
                over.wait(after); W(gate, text)
            th = _th.Thread(target=watch, daemon=True); th.start()

            def end():
                over.set(); th.join()
            return end

        def gate_run(o, nm, gate, go_on, text, gate_s=None):                             # go_on: the log line GO waits for, and the s after it
            end = go_when(o, gate, go_on[0], go_on[1], text) if go_on else None
            os.environ['FAKE_POOL1_SLOW'] = '1.5'; os.environ['FAKE_POOL2_SLOW'] = '3'; os.environ['FAKE_POOL2_LOG'] = o + '/RUN.log'
''',
)
GATE_RUN_END = (
    r'''                os.environ.pop('FAKE_POOL1_SLOW', None); os.environ.pop('FAKE_POOL2_SLOW', None)
            j_ =''',
    r'''                if end:
                    end()
                os.environ.pop('FAKE_POOL1_SLOW', None); os.environ.pop('FAKE_POOL2_SLOW', None); os.environ.pop('FAKE_POOL2_LOG', None)
            j_ =''',
)
E17_GO = (
    r'''gate_run(t + '/o17go', 'tg17go', g17, 4.0, ''',
    r'''gate_run(t + '/o17go', 'tg17go', g17, ('the engine waits for GO there', 2), ''',
)
GATE_RUN18 = (
    r'''        def gate_run18(o, nm, gate, write_after, text, base, env=None, late=True):
            if write_after is not None:
                _th.Timer(write_after, lambda: W(gate, text)).start()
            env = dict({'FAKE_POOL1_SLOW': '1.5', 'FAKE_POOL2_SLOW': '3'}, **(env or {}))
''',
    r'''        def gate_run18(o, nm, gate, write_after, text, base, env=None, late=True, gate_s=None):
            end = None                                                                   # write_after: s after the start, or as gate_run's go_on
            if isinstance(write_after, tuple):
                end = go_when(o, gate, write_after[0], write_after[1], text)
            elif write_after is not None:
                _th.Timer(write_after, lambda: W(gate, text)).start()
            env = dict({'FAKE_POOL1_SLOW': '1.5', 'FAKE_POOL2_SLOW': '3', 'FAKE_POOL2_LOG': o + '/RUN.log'}, **(env or {}))
''',
)
GATE_RUN18_ARGS = (
    r'''(['--l05-recipe-late'] if late else []))))
''',
    r'''(['--l05-recipe-late'] if late else [])
                              + (['--l05-gate-s', str(gate_s)] if gate_s else []))))
''',
)
GATE_RUN18_END = (
    r'''                for k_ in env:
''',
    r'''                if end:
                    end()
                for k_ in env:
''',
)
E18_SEALED = (
    r''''tg18s', g18s, 6.0, ''',
    r''''tg18s', g18s, ('the second pool ended rc 5 AFTER the seal', 0), ''',
)
E18_NO_GO = (  # None: the text that follows is never written
    r''''tg18n', g18n, 6.0, ''',
    r''''tg18n', g18n, None, ''',
)
E18_NOT_SEALED = (
    r'''env={'FAKE_POOL2_RC': '5'}, late=False)
''',
    r'''env={'FAKE_POOL2_RC': '5'}, late=False, gate_s=@WAIT_LIMIT_S@)
        if 'NO GO in @WAIT_LIMIT_S@ s' in x:
            W(g18n + '.never', 'the STOP of the gate after the second pool ended rc 5\n')
''',
)


def line(start, files, mark=None):
    """the change that lets one test line know the notes of its run: start, the first words of its name; files, the files whose notes it
    reads; mark, the file the stand-in engine must have written"""
    return f"ok.append(('{start}", f"ok.append(heard({files}, {mark}, '{start}"


LINES = [
    line("edition 12 (O): the engine starts beside the second pool on the OPEN test day", "[mark12]", "mark12"),
    line("edition 15 (Y): --early-second 3 --early-mb 16000: the second pool started", "[pool15, mark15]", "mark15"),
    line("edition 17 (G): --l05-gate: layer 0 ended", "[g17, t + '/o17go/RUN.log']"),
    line("edition 17 (G): a gate saying STOP:", "[t + '/o17stop/RUN.log']"),
    line("edition 17 (G): no GO within --l05-gate-s 3:", "[t + '/o17none/RUN.log']"),
    line("edition 18 (L): --l05-recipe-late: the base", "[t + '/o18go/RUN.log']"),
    line("edition 18 (L): the gate STOPS the run", "[t + '/o18bad%d/RUN.log' % i for i in range(4)]"),
    line("edition 22 (N): the gate\\'s MEMBERS line", "[t + '/o22go/RUN.log']"),
    line("edition 22 (N): the gate STOPS the run", "[t + '/o22bad%d/RUN.log' % i for i in range(3)]"),
    line("edition 18 (L1): the second pool ended rc 5 AFTER the seal", "[g18s, t + '/o18sealed/RUN.log']"),
    line("edition 18 (L1): the second pool ended rc 5 with the day NOT sealed", "[g18n, t + '/o18noseal/RUN.log']"),
]
CHANGES = [POOL_WAIT, POOL_1, POOL_2, ENGINE_MARK, ENGINE_LIMIT, HEARD, E12_SET, E12_POP, E15_SET, E15_POP, GATE_RUN, GATE_RUN_END, E17_GO,
           GATE_RUN18, GATE_RUN18_ARGS, GATE_RUN18_END, E18_SEALED, E18_NO_GO, E18_NOT_SEALED, *LINES]


def apply(text, wait_limit_s):
    """-> (the new text, []), or ("", the places that are not there exactly once, after the line that opens the self-test part)"""
    if text.count(OPENS) != 1:
        return "", [f"the line '{OPENS}' is there {text.count(OPENS)} times"]
    opens, places, bad = text.index(OPENS), [], []
    for old, new in CHANGES:
        n = text.count(old)
        if n == 1 and text.index(old) > opens:
            places.append((text.index(old), old, new))
        else:
            first = next(x for x in old.splitlines() if x.strip()).strip()
            bad.append(f"'{first[:90]}' is there {n} times" + (", before the self-test part" if n == 1 else ""))
    if bad:
        return "", bad
    out, done = [], 0
    for at, old, new in sorted(places):
        if at < done:
            return "", [f"two places overlap at '{old.strip()[:90]}'"]
        out += [text[done:at], new.replace(LIMIT, str(wait_limit_s))]
        done = at + len(old)
    return "".join(out) + text[done:], []
