"""uc_policy.py (UI_CHAT V1_3, UI seat): builds, as pure data, what one chat turn is allowed to be: the claude command line, the claude settings (the hook),
the hook's policy file and the system prompt. Nothing here starts a process or touches the network."""
import glob, json, os, sys

TOOLS = 'Read,Glob,Grep,Write,Edit,Bash'
HOOKED = 'Bash|Read|Glob|Grep|Write|Edit|NotebookEdit|WebFetch|WebSearch|Task'
SYSTEM = ('You are the chat of the owner\'s volat-agent program and of the Crypto Alarm Desk. You may read the released tools and Skills under %(release)s and the data of the days '
          '%(a)s to %(b)s. You may read and write files inside the desk folder(s) %(desk)s and your own work folder, nothing else. You do not run code from the desk folder, start jobs, '
          'delete, use git or touch credentials. Answer from the data and name the tool and days you used under each answer. When a request, or a step of a desk command, needs '
          'something you may not do, say which step and why in one sentence and go on with the rest.')


def claude_bin(s):
    found = sorted(glob.glob(s['claude_glob']))
    return found[-1] if found else ''


def policy(s, work_dir):
    return {'own_dir': work_dir, 'release_root': s['release_root'], 'data_roots': list(s['data_roots']), 'desk_roots': list(s['desk_roots']),
            'day_from': s['day_from'], 'day_to': s['day_to']}


def claude_settings(hook_cmd):
    return {'hooks': {'PreToolUse': [{'matcher': HOOKED, 'hooks': [{'type': 'command', 'command': hook_cmd}]}]}}


def hook_command(code_dir, policy_path):
    return '%s -B %s %s' % (sys.executable, os.path.join(code_dir, 'uc_hook.py'), policy_path)


def argv(s, claude, prompt, session_id, resume, settings_path):
    """the whole command line of one turn; the first turn names the session, later turns resume it"""
    a = [claude, '-p', '--output-format', 'stream-json', '--verbose', '--include-partial-messages', '--model', s['model'],
         '--tools', TOOLS, '--permission-mode', 'dontAsk', '--allowedTools', TOOLS, '--strict-mcp-config', '--setting-sources', '',
         '--settings', settings_path,
         '--append-system-prompt', SYSTEM % {'release': s['release_root'], 'a': s['day_from'], 'b': s['day_to'], 'desk': ', '.join(s['desk_roots'])}]
    for d in s['plugin_dirs']:
        a += ['--plugin-dir', d]
    a += ['--resume', session_id] if resume else ['--session-id', session_id]
    return a + ['--', prompt]


def env(base):
    """the environment of a turn: the caller's, without any key or token that would make claude bill an API"""
    return {k: v for k, v in base.items() if not (k.startswith('ANTHROPIC_') or k.startswith('CLAUDE_CODE_USE_') or k.endswith('_API_KEY'))}
