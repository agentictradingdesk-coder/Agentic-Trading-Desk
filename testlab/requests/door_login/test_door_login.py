import os, py_compile, re; p = os.environ["STAGED"]; s = open(p).read(); py_compile.compile(p, doraise=True)
m = re.search(r'"CLAUDE_CONFIG_DIR": os\.path\.expanduser\("([^"]+)"\)', s); assert m and m.group(1) == "~/.claude-c", m and m.group(1)
assert os.path.isdir(os.path.expanduser("~/.claude-c")); print("PASS door uses the crew login ~/.claude-c")
