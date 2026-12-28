#!/usr/bin/env python3
"""u2_readers/chat_state.py (UI2 V2.45, UI seat, 4 Nov 2026): the Chat tab's ONE reader. It does not chat and computes nothing: it says whether the chat runner
(UI_CHAT, its own small process) is up, and where (port, token), and starts it when it is not (as the live history keeper is started). Each ask touches
<U2_CHAT_STATE>/chat.asked; the runner ends by itself after its idle time without an ask. Settings: U2_CHAT_STATE (the runner's own work folder), U2_CHAT_RUNNER
(uc_runner.py of the released UI_CHAT), U2_CHAT_SETTINGS (its uc_settings.json). The token is read from state.json (mode 600) and handed to the page: UI2 listens on 127.0.0.1 only."""
import json, os, subprocess, sys, threading, time

_LOCK = threading.Lock()
_KIDS = []
START_WAIT_S = 6.0


def _read_json(p):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def pid_alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def _gone(why):
    return {'word': 'ABSENT', 'show': 'chat runner not set up', 'why': why}


def answer(env=None, py=None):
    """{'runner': {'up', 'port', 'token'}, 'read_from'} or an absence with its word"""
    env = os.environ if env is None else env
    d, runner, sett = env.get('U2_CHAT_STATE', ''), env.get('U2_CHAT_RUNNER', ''), env.get('U2_CHAT_SETTINGS', '')
    if not (d and runner and sett):
        return _gone('U2_CHAT_STATE, U2_CHAT_RUNNER and U2_CHAT_SETTINGS are not all set in the settings file.')
    if not os.path.isfile(runner):
        return _gone('The runner file %s is not there: UI_CHAT is not installed.' % runner)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'chat.asked'), 'a'):
        os.utime(os.path.join(d, 'chat.asked'), None)
    sp = os.path.join(d, 'state.json')
    st = _read_json(sp)
    up = bool(st) and pid_alive(st.get('pid'))
    if not up and _LOCK.acquire(blocking=False):
        try:
            _KIDS[:] = [k for k in _KIDS if k.poll() is None]
            if not _KIDS:
                if st:
                    try:
                        os.remove(sp)                                     # a dead runner's state must not be read as an answer
                    except OSError:
                        pass
                with open(os.path.join(d, 'runner.err.log'), 'a') as err:
                    _KIDS.append(subprocess.Popen([py or sys.executable, '-B', runner, '--serve', sett], start_new_session=True,
                                                  stdout=err, stderr=err))
        finally:
            _LOCK.release()
        t0 = time.time()
        while time.time() - t0 < START_WAIT_S:
            st = _read_json(sp)
            if st and pid_alive(st.get('pid')):
                up = True
                break
            if _KIDS and _KIDS[-1].poll() is not None:                    # it ended at once (refused to start): its words are in runner.err.log
                break
            time.sleep(0.1)
    if not up:
        why = ''
        try:
            with open(os.path.join(d, 'runner.err.log')) as f:
                why = f.read().strip().splitlines()[-1][:300]
        except (OSError, IndexError):
            pass
        return {'word': 'NOT_YET', 'show': 'chat runner not running', 'why': why or 'The runner is starting; ask again in a moment.', 'read_from': sp}
    return {'runner': {'up': True, 'port': st['port'], 'token': st['token']}, 'read_from': sp}
