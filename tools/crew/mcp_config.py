#!/usr/bin/env python3
"""The outside tool servers (MCP servers) one agent may use, for its start line; and the rules they must follow.

usage: python3 tools/mcp_config.py <agent>     prints the JSON that tools/start_agent.sh passes to --mcp-config
       python3 tools/mcp_config.py --check     lists every problem with the project's connectors; exit 1 if any
why: book chapter 22
A server reaches an agent's session only if it is in .mcp.json AND named in team.toml as [connectors.<name>] with:
  access = "read" (it only looks things up) or "write" (it can change, delete or send something),
  roles  = the agents that may use it (every other agent starts without it),
  why    = one line: what the team needs it for.
The start line adds --strict-mcp-config, so no other source is read: not the project's .mcp.json directly, not the
owner's own connectors, plugins or settings. A role uses a server's tools only if its role file lists them
(mcp__<server>__<tool>), and no tool of a "write" server may be pre-approved in .claude/settings.json or
.claude/settings.local.json (both are read): at night it is refused, by day the owner is asked. A server named "read" is
asked for its tools (initialize, then tools/list) and every tool must be marked read-only (readOnlyHint); one that offers
a tool that is not, or cannot be asked, fails. If anything is wrong or unreadable, the agent gets no server at all
(fail closed).
Some start lines fetch a program from the net and run it (uvx, npx). Such a line must name the version, or it can be
another program tomorrow. And a check fetches nothing: a program that is not here yet waits until you have started it once
by hand.
"""
import os as _os, sys as _sys
_REAL = _os.path.abspath(__file__)
if _os.path.islink(_REAL):   # tools/<name> is a pointer to <folder>/<name>: follow that one link only
    _REAL = _os.path.normpath(_os.path.join(_os.path.dirname(_REAL), _os.readlink(_REAL)))
# tools/<name>, wherever this file sits: its own folder under tools/ (crew, disk, ...) or tools/ itself
_TOOLFILE = (_os.path.join(_os.path.dirname(_os.path.dirname(_REAL)), _os.path.basename(_REAL))
             if _os.path.basename(_os.path.dirname(_REAL)) in ('crew', 'disk', 'data', 'research', 'models', 'trading', 'screens', 'building') else _REAL)
if __name__ == "__main__" and _os.path.dirname(_TOOLFILE) not in _sys.path:
    _sys.path.insert(0, _os.path.dirname(_TOOLFILE))   # sibling tools are imported from tools/
import json
import os
import re
import shutil
import subprocess
import sys

TOOLS = os.path.dirname(_TOOLFILE)
LAB = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
NOT_HERE = "its program is not on this computer"
# These fetch a program from the net and start it. In a check they have to do without the net.
FETCHERS = {"uvx": "UV_OFFLINE", "npx": "npm_config_offline"}
VERSION = re.compile(r"==\d[\w.]*$|@v?\d+\.\d+\.\d+[\w.+-]*$|@[0-9a-f]{40}$")


def fetcher(spec):
    name = os.path.basename(str(spec.get("command", ""))) if isinstance(spec, dict) else ""
    return name if name in FETCHERS else ""


def fetched(spec):
    """The package that a start line fetches: what stands after --from or --package, or else the first word that is no option."""
    words = [w for x in spec.get("args") or [] for w in (str(x).split("=", 1) if str(x).startswith("--") else [str(x)])]
    for option in ("--from", "--package"):
        if option in words[:-1]:
            return words[words.index(option) + 1]
    with_value = ("-p", "--python", "--with", "--index-url", "--registry")
    return next((w for k, w in enumerate(words) if not w.startswith("-") and (k == 0 or words[k - 1] not in with_value)), "")


def _role_tools(lab, role):
    p = os.path.join(lab, ".claude", "agents", role + ".md")
    m = re.match(r"^---\n(.*?)\n---\n", open(p).read(), re.S)
    line = next((l for l in (m.group(1).splitlines() if m else []) if l.startswith("tools:")), "tools:")
    return [t.strip() for t in line.split(":", 1)[1].split(",") if t.strip()]


def list_tools(spec, lab):
    """The tools a local (stdio) server offers, asked the way Claude Code asks (initialize, initialized, tools/list), or
    None when it cannot be asked: not a local command, no answer in 10 seconds, or no tool list in the answer."""
    if not isinstance(spec, dict) or spec.get("type", "stdio") != "stdio" or not spec.get("command"):
        return None
    cmd = [str(spec["command"])] + [str(x) for x in spec.get("args") or []]
    env = dict(os.environ, **{str(k): str(v) for k, v in (spec.get("env") or {}).items()})
    if fetcher(spec):
        env[FETCHERS[fetcher(spec)]] = "true"
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mcp_config", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
    # one message at a time, stdin kept open until the tool list arrives: some servers stop when stdin closes before
    # they have answered, or drop a notification that arrives before their answer to initialize
    import select, time
    try:
        p = subprocess.Popen(cmd, cwd=lab, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True)
    except OSError:
        return None
    end = time.time() + 10

    def answer(want):
        while time.time() < end:
            if not select.select([p.stdout], [], [], max(0.0, end - time.time()))[0]:
                return None
            line = p.stdout.readline()
            if not line:
                return None
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("id") == want:
                return m
        return None

    try:
        p.stdin.write(json.dumps(msgs[0]) + "\n"); p.stdin.flush()
        if answer(1) is None:
            return None
        p.stdin.write(json.dumps(msgs[1]) + "\n" + json.dumps(msgs[2]) + "\n"); p.stdin.flush()
        m = answer(2)
    except (OSError, ValueError):
        return None
    finally:
        p.kill(); p.wait()
    res = m.get("result") if m else None
    if isinstance(res, dict) and isinstance(res.get("tools"), list) and not res.get("nextCursor"):
        return res["tools"]
    return None


def load(lab=LAB):
    """(servers in .mcp.json, connectors in team.toml, problems found while reading)."""
    probs = []
    servers = {}
    mp = os.path.join(lab, ".mcp.json")
    if os.path.isfile(mp):
        try:
            servers = json.load(open(mp)).get("mcpServers", {})
            if not isinstance(servers, dict):
                raise ValueError("mcpServers is not a table")
        except Exception as e:
            probs.append(f".mcp.json cannot be read ({e})")
            servers = {}
    try:
        import team
        conns = team.load(lab).get("connectors", {})
    except Exception as e:
        probs.append(f"team.toml cannot be read ({e})")
        conns = {}
    return servers, conns, probs


def problems(lab=LAB):
    servers, conns, probs = load(lab)
    adir = os.path.join(lab, ".claude", "agents")
    roles = sorted(f[:-3] for f in os.listdir(adir) if f.endswith(".md")) if os.path.isdir(adir) else []
    for name in servers:
        if name not in conns:
            probs.append(f"server '{name}' is in .mcp.json but not named in team.toml [connectors.{name}]")
    for name, c in conns.items():
        if not isinstance(c, dict):
            probs.append(f"[connectors.{name}] is not a table")
            continue
        if name not in servers:
            probs.append(f"[connectors.{name}] names a server that is not in .mcp.json")
        if c.get("access") not in ("read", "write"):
            probs.append(f"[connectors.{name}] access must be \"read\" or \"write\", not {c.get('access')!r}")
        rl = c.get("roles")
        if not (isinstance(rl, list) and rl):
            probs.append(f"[connectors.{name}] has no roles: name the agents that may use it")
        else:
            for r in rl:
                if r not in roles:
                    probs.append(f"[connectors.{name}] names a role with no role file: {r}")
        if not str(c.get("why", "")).strip():
            probs.append(f"[connectors.{name}] has no why: one line on what the team needs it for")
    for r in roles:
        for t in _role_tools(lab, r):
            if t.startswith("mcp__"):
                srv = t.split("__")[1] if t.count("__") >= 1 else ""
                c = conns.get(srv)
                if not isinstance(c, dict) or r not in (c.get("roles") or []):
                    probs.append(f"{r}: lists {t}, but team.toml does not allow server '{srv}' for {r}")
    for fname in ("settings.json", "settings.local.json"):
        try:
            st = json.load(open(os.path.join(lab, ".claude", fname)))
        except Exception:
            st = {}
        allow = (st.get("permissions") or {}).get("allow", []) if isinstance(st, dict) else []
        for a in allow if isinstance(allow, list) else []:
            if isinstance(a, str) and a.startswith("mcp__"):
                srv = a.split("__")[1]
                c = conns.get(srv)
                if not isinstance(c, dict) or c.get("access") != "read":
                    probs.append(f".claude/{fname}: allow rule {a} pre-approves a server that is not named as read-only "
                                 f"(a write server's tools must be refused at night and asked by day)")
    for name, spec in servers.items():
        if fetcher(spec) and not VERSION.search(fetched(spec)):
            probs.append(f"server '{name}': its start line fetches {fetched(spec) or 'a program'} without naming the version, so it can be "
                         f"another program tomorrow. Write the one you have tried (name==1.2.3, name@1.2.3 or a whole commit)")
    for name, c in conns.items():
        if isinstance(c, dict) and c.get("access") == "read" and name in servers:
            program = str(servers[name].get("command", "")) if isinstance(servers[name], dict) else ""
            if program and shutil.which(program) is None:
                probs.append(f"[connectors.{name}]: {NOT_HERE} ({program}); every agent starts without it")
                continue
            tl = list_tools(servers[name], lab)
            if tl is None and fetcher(servers[name]):
                probs.append(f"[connectors.{name}]: {NOT_HERE} yet, or it does not answer. A check fetches nothing from the net: start "
                             f"{fetched(servers[name])} once by hand with its line in .mcp.json; until then every agent starts without it")
                continue
            if tl is None:
                probs.append(f"[connectors.{name}] is named \"read\" but its server cannot list its tools (initialize, "
                             f"tools/list): what it can do cannot be checked")
                continue
            for t in tl:
                ann = t.get("annotations") if isinstance(t, dict) else None
                if not (isinstance(ann, dict) and ann.get("readOnlyHint") is True):
                    tname = t.get("name", "?") if isinstance(t, dict) else "?"
                    probs.append(f"[connectors.{name}] is named \"read\" but its server offers {tname}, which is not marked "
                                 f"read-only: start it read-only, or name it \"write\"")
    return probs


def for_agent(agent, lab=LAB):
    servers, conns, _ = load(lab)
    probs = problems(lab)
    if probs:
        return {"mcpServers": {}}, probs
    mine = {n: servers[n] for n, c in conns.items() if agent in c.get("roles", [])}
    return {"mcpServers": mine}, []


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--check":
        probs = problems()
        for p in probs:
            print("FAIL  " + p)
        _, conns, _ = load()
        print(f"\n{len(probs)} problem(s)" if probs else f"connectors in order ({len(conns)} named)")
        sys.exit(1 if probs else 0)
    cfg, probs = for_agent(sys.argv[1])
    for p in probs:
        print(f"mcp_config: {p}; this agent starts with no outside server", file=sys.stderr)
    print(json.dumps(cfg, separators=(",", ":")))


if __name__ == "__main__":
    main()
