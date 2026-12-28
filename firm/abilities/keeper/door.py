"""The door for agents that have no terminal: the same abilities as tools, over MCP (one JSON message per line, on stdin and stdout).

    {"mcpServers": {"abilities": {"command": "python3", "args": ["ability.py", "serve", "--as", "analyst"]}}}

Behind this door an agent can only do what the keeper offers: it reads the files of its work, writes what its step has to leave, and says done.
Who it is stands in the line that starts it, so it cannot call itself somebody else. It speaks the newest MCP (2026-07-28, no handshake) and
the older ones that begin with initialize. Nothing but Python's own library.
"""
import json
import os
import sys

NEW, OLD = ["2026-07-28"], ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
META = "io.modelcontextprotocol/"
PART = 40000                                                                 # so many characters of a file at once


class Door:
    """tools = [(name, what it does, {argument: what it is}, [those that must be there], the function, does it only read?)]"""

    def __init__(self, name, version, instructions, tools, no):
        self.me, self.instructions, self.tools, self.no = {"name": name, "version": version}, instructions, {t[0]: t for t in tools}, no
        self.old = False                                                     # somebody began with initialize

    def listed(self):
        kinds = {"text": {"type": "string"}, "number": {"type": "integer"}, "amount": {"type": "number"}, "names": {"type": "object", "additionalProperties": {"type": "string"}}}
        out = []
        for name, does, args, must, _, reads in self.tools.values():
            props = {}
            for a, (kind, what) in args.items():
                props[a] = {**kinds[kind], "description": what}
            out.append({"name": name, "description": does, "inputSchema": {"type": "object", "properties": props, "required": must, "additionalProperties": False},
                        "annotations": {"readOnlyHint": reads, "destructiveHint": False, "openWorldHint": False}})
        return out

    def call(self, name, args):
        """(words, did it go wrong?)"""
        if name not in self.tools:
            return f"There is no tool {name!r}. There is: {', '.join(self.tools)}", True
        _, _, know, must, run, _ = self.tools[name]
        args = args if isinstance(args, dict) else {}
        bad = [f"{k} is missing: {know[k][1]}" for k in must if k not in args] + [f"I do not know {k}. There is: {', '.join(know) or 'nothing to give'}" for k in args if k not in know]
        for k, v in args.items():
            if k in know and (isinstance(v, bool) or not isinstance(v, {"text": str, "number": int, "amount": (int, float), "names": dict}[know[k][0]])):
                bad.append(f"{k} has to be {dict(text='words', number='a whole number', amount='a number', names='names with their values')[know[k][0]]}")
            elif k in know and know[k][0] in ("number", "amount") and not -1e15 < v < 1e15:                    # NaN is a number for JSON in Python, and it is smaller and bigger than nothing
                bad.append(f"{k} is {v}, and that is no number to work with")
        if bad:
            return "NO. " + "; ".join(bad), True
        try:
            return run(**args), False
        except self.no as e:
            return f"NO. {e}", True

    def answer(self, message):
        """the answer to one message, or None when there is nothing to answer"""
        id_, method, params = message.get("id"), message.get("method"), message.get("params") or {}
        if id_ is None or method is None:
            return None

        def error(code, words, **data):
            return {"jsonrpc": "2.0", "id": id_, "error": {"code": code, "message": words, **({"data": data} if data else {})}}
        meta = params.get("_meta") or {}
        wants = meta.get(META + "protocolVersion")
        if method == "initialize":
            self.old = True
            asked = params.get("protocolVersion")
            return {"jsonrpc": "2.0", "id": id_, "result": {"protocolVersion": asked if asked in OLD else OLD[0], "capabilities": {"tools": {}}, "serverInfo": self.me,
                                                          "instructions": self.instructions}}
        if wants is None and not self.old:
            return error(-32602, f"_meta has to say {META}protocolVersion")
        if wants is not None and wants not in NEW:
            return error(-32022, "Unsupported protocol version", supported=NEW, requested=wants)
        if wants is not None and META + "clientCapabilities" not in meta:
            return error(-32602, f"_meta has to say {META}clientCapabilities")
        keep = {}
        if method == "server/discover":
            result, keep = {"supportedVersions": NEW, "capabilities": {"tools": {}}, "instructions": self.instructions}, {"ttlMs": 3600000, "cacheScope": "private"}
        elif method == "tools/list":
            result, keep = {"tools": self.listed()}, {"ttlMs": 3600000, "cacheScope": "private"}
        elif method == "tools/call":
            words, wrong = self.call(params.get("name"), params.get("arguments"))
            result = {"content": [{"type": "text", "text": words}], "isError": wrong}
        elif method == "ping":
            result = {}
        else:
            return error(-32601, f"There is no {method}")
        if wants is not None:
            result = {"resultType": "complete", **result, **keep, "_meta": {META + "serverInfo": self.me}}
        return {"jsonrpc": "2.0", "id": id_, "result": result}

    def open(self, come=None, go=None):
        """answers until nobody is there any more"""
        come, go = come or sys.stdin.buffer, go or sys.stdout.buffer
        for line in come:
            if not line.strip():
                continue
            try:
                message = json.loads(line)
                if not isinstance(message, dict):
                    raise ValueError
            except ValueError:
                answer = {"jsonrpc": "2.0", "error": {"code": -32700, "message": "This is not one JSON message on one line"}}
            else:
                try:
                    answer = self.answer(message)
                except Exception as e:                                       # noqa: BLE001  the door stays open, whatever happens behind it
                    print(f"{type(e).__name__}: {e}", file=sys.stderr)
                    answer = {"jsonrpc": "2.0", "id": message.get("id"), "error": {"code": -32603, "message": f"Something went wrong in here: {type(e).__name__}"}}
            if answer is not None:
                go.write(json.dumps(answer, ensure_ascii=False).encode() + b"\n")
                go.flush()


def inside(path, places, no):
    """the real path of a file, if it lies in one of these places"""
    real = os.path.realpath(path)
    if not any(os.path.commonpath([real, os.path.realpath(p)]) == os.path.realpath(p) for p in places if os.path.exists(p)):
        raise no(f"{path} lies outside of what you may read.")
    return real


def abilities_tools(who, shop, places=None):
    """the tools of the abilities, for one agent. shop = the module ability.py; places = where its files may come from"""
    no = shop.Refused

    def work(name):
        if os.path.basename(name) != name or name.startswith((".", "_")):
            raise no(f"{name!r} is not the name of a work.")
        w = shop.work(name)
        w.door = True
        return w

    def abilities():
        out = []
        for name, state, x in shop.listed():
            if state == "ready":
                out.append(f"{name}: {x.does} {x.use_when}\n   begin it with: " + "; ".join(f"{k} = {v}" for k, v in {**x.given, **x.words}.items()))
        mine = []
        for name in sorted(os.listdir(shop.runs())) if os.path.isdir(shop.runs()) else []:
            try:
                w = shop.work(name)
            except (no, shop.NotRight):
                continue
            if w.state in ("open", "asks"):
                turn = "a person" if w.state == "asks" or w.step.by == "person" else w.step.by if w.step.by != "another agent" else f"an agent other than {', '.join(sorted(set(w.agents)))}"
                mine.append(f"{name}: step {w.at + 1}, {w.step.name}. It is the turn of {turn}")
        return ("\n\n".join(out) or "There is no ability that is ready.") + ("\n\nOpen work:\n" + "\n".join(mine) if mine else "")

    def begin(ability, given):
        x = shop.Ability(shop.find(ability) if os.path.basename(ability) == ability else ability)
        files = {k: inside(v, places or [os.getcwd()], no) if k in x.given and v else v for k, v in given.items()}
        w = shop.Work.begin(x, files, who, shop.runs())
        w.door = True
        return w.next()

    def read(work_, file, start=0):
        w = work(work_)
        if os.path.basename(file) != file or file.startswith(("_", ".")):
            raise no(f"{file!r} is not a file of this work.")
        path, see = os.path.join(w.folder, file), w.to_see()
        if not os.path.isfile(path):
            raise no(f"There is no {file}. There is: {', '.join(see)}")
        if file not in see and who not in w.agents:                           # whoever did a step before cannot do this one, so they may look
            raise no(f"{file} is not for your eyes in this step: {w.step.name}. You may look at {', '.join(see)}.")
        text = shop.sentences.Folder(w.folder).text(file)
        part = text[start:start + PART]
        return part + (f"\n\n[there is more: read on with start = {start + PART}, it has {len(text)} characters]" if start + PART < len(text) else "")

    def write(work_, file, text):
        w = work(work_)
        w.may_write(who, file)
        with open(os.path.join(w.folder, file), "w", encoding="utf-8", newline="") as fh:
            fh.write(text if text.endswith("\n") else text + "\n")
        return f"{file} is there, {len(text)} characters. When everything of this step is there: done"

    name = {"work": ("text", "the name of the work, like check-prices-1")}
    return [
        ("abilities", "What you can do here, what each ability needs, and which work is open.", {}, [], abilities, True),
        ("begin", "Begins a piece of work with one of the abilities. Gives back the first step that is yours.",
         {"ability": ("text", "its name, like check-prices"), "given": ("names", "what it needs: {\"prices\": \"data/prices.csv\"}. For a file: where it lies")}, ["ability", "given"], begin, False),
        ("next", "What is to do now in a work.", name, ["work"], lambda work_: work(work_).next(), False),
        ("read", "Reads a file of a work.", {**name, "file": ("text", "like report.txt"), "start": ("number", "from this character on, for long files")}, ["work", "file"], read, True),
        ("write", "Writes a file that your step has to leave. Nothing else can be written.", {**name, "file": ("text", "like numbers.csv"), "text": ("text", "everything that stands in it")},
         ["work", "file", "text"], write, False),
        ("done", "Your step is done. The keeper looks at it and says what is not right, or what comes next.", name, ["work"], lambda work_: work(work_).done(who), False),
        ("drop", "Ends a work that you began with the wrong files, or that makes no sense any more. Nothing of it may be used.", {**name, "why": ("text", "what was wrong")}, ["work", "why"],
         lambda work_, why: work(work_).drop(who, why), False),
    ]


def with_work(tools):
    """a function cannot have an argument called work here, so the tools call it work_"""
    def one(run, args):
        return lambda **k: run(**{("work_" if x == "work" else x): v for x, v in k.items()}) if "work" in args else run(**k)
    return [(n, d, a, m, one(run, a), r) for n, d, a, m, run, r in tools]


HOW = ("Abilities are things you can do step by step, and a program looks at every step. Call abilities first. Then begin, read what the step asks, "
       "write the files it has to leave, and call done. If the answer is NOT YET, repair what it says. If it is STOP, a person has to decide: say so and end.")


def abilities(who, shop):
    Door("abilities", "1.0.0", HOW, with_work(abilities_tools(who, shop)), (shop.Refused, shop.NotRight)).open()
