112a113,125
> def publish_faults(staged):
>     """The crew folder is published: a staged file must hold no person's name, message id, dated owner quote or bad word
>     (tools/crew/check_publish_clean.py and its allow list)."""
>     chk = os.path.join(TEAM, "tools", "crew", "check_publish_clean.py")
>     if not os.path.isfile(chk):
>         return [f"the publish check {chk} is missing"]
>     r = subprocess.run([sys.executable, chk, staged], capture_output=True, text=True)
>     if r.returncode == 0:
>         return []
>     hits = [l for l in r.stdout.splitlines() if "\t" in l][:3]
>     return ["the staged file is not fit to publish (no name, message id, dated owner quote or bad word): " + " | ".join(hits)]
> 
> 
131a145,146
>     if os.path.isfile(staged):
>         why += publish_faults(staged)

live: testlab/keeper/lab_install.py. The crew folder is published; the gate now refuses a staged file the publish check flags (tools/crew/check_publish_clean.py, from Scribe). Test fails on live, passes staged.
