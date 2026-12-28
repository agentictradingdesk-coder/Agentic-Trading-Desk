"""T4 step 8 mutants (V0_14 LIVE4_KIT2: on the V0_14 runners; the V0_13 ll_dayroll_v2 mutant replaced by ten V0_14 WARM mutants, killed by test_warm_v0_14): each rule's mutant on a copy of the install, the test that must kill it. python3 -B run_mutants_t4.py <install copy> <work> <settings>"""
import os, shutil, subprocess, sys
I, W, S = sys.argv[1:4]; PY = sys.executable
L0 = 'tree/layer0_LAYER0_V1_2_4/tree/testbed/value_audit/code/L0_y52f11/value_audit/code'
M = [('day-end stop back', 'code/ll_coin_run_v5.py', "end = time.time() + float(run_min) * 60 if float(run_min) > 0 else float('inf')", "end = min(time.time() + float(run_min) * 60, (d0 + 86_400_000_000) / 1e6)", 't4', 'U1_no_stop_at_day_end'),
     ('minute -1 at 00:00:xx', 'code/ll_ctxm_run_v5.py', 'k0 = min(max(0, (now() - d0) // MIN - 1), 1439)', 'k0 = min((now() - d0) // MIN - 1, 1439)', 't4', 'M1_start_minute_index_in_window'),
     ('research first', 'code/ll_ctx_live_v4.py', 'return SEED_LAST is None or int(d) > int(SEED_LAST)', 'return False', 't4', 'U4_past_day_from_own_store'),
     ('gap counts 5 s stamps', 'code/ll_inputs_run_v4.py', 'if a_.isdigit() and int(a_) < u and int(a_) % MIN == 0:', 'if a_.isdigit() and int(a_) < u:', 't4', 'M3_gap_row_after_midnight_start'),
     ('no roll in flush', 'code/ll_flush_run_v3.py', "    for ev_ in clock.events(u):", "    for ev_ in ():", 'roll', 'R7_runners_roll'),
     ('C4 rebase keeps unk', 'code/ll_c4_live_v2.py', 'self.unk[:n + 1 - s] = self.unk[s:] - self.unk[s]; self.unk[n + 1 - s:] = 0', 'pass', 'c4', 'test_c4_rebase_v1'),
     ('roll keeps old-day caches', 'code/ll_ctx_live_v4.py', 'if any(int(x) >= old for x in ds)', 'if False', 'roll', 'R6_ctx_roll_day'),
     ('main roll forgets E1 hours', 'code/ll_inputs_run_v4.py', 's05b = s05b[24:] + [empty] * 24', 's05b = s05b', 'roll', 'R7_runners_roll'),
     ('lab_days back in settings', 'settings/SETTINGS_service.env', 'SEED_DAYS=${HOME_DIR}/volat_store/livelayer_shadow/own_days_v0_13/seed', 'SEED_DAYS=${HOME_DIR}/volat_store/lab_days', 't4', 'S1_start_reads_no_outside_setting'),
     ('dev roster back', 'code/ll_roster_v1.py', "            m.roster = lambda D, forensics=None, _g=got: _g", "            pass", 'roll', 'R4_roster'),
     ('V0_14 slot never written', 'code/ll_warm_v1.py', "p = self.slots.write(now_ns, checked(make_state, lin, self.nw < 3), sync=False)", "p = None", 'warm', 'W3_start_kind'),
     ('V0_14 lineage not carried', 'code/ll_warm_v1.py', "self.lineage = st['lineage'] if st is not None and st.get('lineage') else str(now_ns)", "self.lineage = str(now_ns)", 'warm', 'W3_start_kind'),
     ('V0_14 p60 base dropped', 'code/ll_c4_parts_v1.py', "p60 = [t_['p0']]", "p60 = [0]", 'warm', 'W4_c4_parts'),
     ('V0_14 unk not rebuilt', 'code/ll_c4_parts_v1.py', "x.unk[2:E + 2] = np.cumsum(~x.known[1:E + 1])", "x.unk[2:E + 2] = 0", 'warm', 'W4_c4_parts'),
     ('V0_14 blocks not counted', 'code/ll_c4_parts_v1.py', "        if len(bs) * 60 != E or len(pi) * 60 != E:\n            return False", "        if False:\n            return False", 'warm', 'W4_c4_parts'),
     ('V0_14 day part keeps today', 'code/ll_ctx_live_v4.py', "if not ds or max(ds) >= today or", "if not ds or", 'warm', 'W7_ctx_day_part'),
     ('V0_14 part rewritten', 'code/ll_parts_v1.py', "        if os.path.exists(p):\n            return 'KEPT'\n        os.makedirs", "        if os.path.exists(p):\n            open(p, 'wb').close()\n        os.makedirs", 'warm', 'W2_parts'),
     ('V0_14 torn part raises', 'code/ll_parts_v1.py', "        except Exception as ex:\n            self.seen.append('%s=%s/%s unreadable", "        except KeyError as ex:\n            self.seen.append('%s=%s/%s unreadable", 'warm', 'W2'),
     ('V0_14 guard admits', 'code/ll_warm_v1.py', "refuse_start(['OUTSIDE_PATH %s' % x for x in outside_paths(ps, roots)], 'settings')", "refuse_start([], 'settings')", 'warm', 'W8_guard_kit'),
     ('V0_14 main class let into the slot', 'code/ll_warm_v1.py', "            if bad:\n                print('MAIN CLASS IN SLOT", "            if False:\n                print('MAIN CLASS IN SLOT", 'warm', 'W9_no_main_class_in_slot'),
     ('V0_14 Tail kept in main slot', 'code/ll_inputs_run_v4.py', "            st[k] = ('TAIL', st[k].s, st[k].parts, st[k].h)", "            pass", 'warm', 'W9'),
     ('V0_14 windows day pickled with its Source', 'code/ll_ctx_live_v4.py', "            if B is not None and type(o) is getattr(B, 'WDay', None):", "            if False:", 'warm', 'W7_ctx_day_part'),
     ('V0_14 maps copied as bytes', 'code/ll_ctx_live_v4.py', "            if isinstance(o, np.memmap) and getattr(o, 'filename', None) and isinstance(o.base, mmap.mmap):", "            if False:", 'warm', 'W7_ctx_day_part'),
     ('V0_14 bad day-part entry raises', 'code/ll_ctx_live_v4.py', "            except Exception as e:\n                bad.append('%r %s' % (k, repr(e)[:160]))", "            except KeyError as e:\n                bad.append('%r %s' % (k, repr(e)[:160]))", 'warm', 'W7_ctx_day_part'),
     ('V0_14 map folder not checked', 'code/ll_ctx_live_v4.py', "    if MM_DIR is None or not os.path.realpath(f).startswith(", "    if False and not os.path.realpath(f).startswith(", 'warm', 'W7_ctx_day_part'),
     ('V0_14 planned limit dropped', 'code/ll_warm_v1.py', "pg = SL.planned_gap(note, self.planned_gap_s); self.planned = pg", "pg = SL.planned_gap(note, self.planned_gap_s); self.planned = None", 'warm', 'W3_start_kind'),
     ('V0_14 no catch-up in main', 'code/ll_inputs_run_v4.py', "    nextm = max(WST['lastu'] + MIN, now() // MIN * MIN)", "    pass", 'warm', 'W5_runners_warm')]
killed = 0
for k, (name, f, a, b, which, test) in enumerate(M):
    d = os.path.join(W, 'm%02d' % k, os.path.basename(I))
    if not os.path.exists(d): shutil.copytree(I, d, symlinks=True)
    p = os.path.join(d, f); s = open(p).read(); assert s.count(a) == 1, (name, s.count(a)); open(p, 'w').write(s.replace(a, b))
    st = S if f != 'settings/SETTINGS_service.env' else None
    if st is None:
        st = os.path.join(d, 'settings', 'SETTINGS_local.env'); open(st, 'w').write(open(S).read().replace('SEED_DAYS=${HOME_DIR}/volat_store/livelayer_shadow/own_days_v0_13/seed', 'SEED_DAYS=${HOME_DIR}/volat_store/lab_days'))
        shutil.copy(st, os.path.join(d, 'settings', 'SETTINGS_service.env'))
    cmd = {'t4': [PY, '-B', d + '/tests/test_t4_live_inputs_roll.py', d, '--only', test], 'roll': [PY, '-B', d + '/tests/test_roll_v1.py', d, st],
           'c4': [PY, '-B', d + '/tests/test_c4_rebase_v1.py', d + '/code', d + '/' + L0], 'warm': [PY, '-B', d + '/tests/test_warm_v0_14.py', d, d + '/' + L0]}[which]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=W); line = [l for l in (r.stdout + r.stderr).splitlines() if test in l][:1]
    ok = r.returncode != 0 and any(l.startswith('FAIL') for l in line); killed += ok
    print('%s mutant %d %s -> %s' % ('KILLED' if ok else 'ALIVE', k + 1, name, (line[0] if line else (r.stdout + r.stderr)[-200:]).replace(d, '<m>')[:220]), flush=True)
print('MUTANTS %d of %d killed' % (killed, len(M)))
sys.exit(0 if killed == len(M) else 1)
