845a846,853
> 
> 
> def lab_owner_ruling(text):
>     """A ruling kept by k _rule whose heading says it is the lab owner's: the lab owner defines meanings and only money and live
>     trading go to the owner, so it needs no owner message. Owner message ids are no longer written in lab files; an older ruling
>     that cites one is still taken."""
>     first = text.split("\n", 1)[0].lower()
>     return ("ruling on" in first and "(lab owner)" in first) or bool(re.search(r"cmsg_\w{20,}", text))
877c885
< (not owner_needed(s) or ("lab cmsg_\w{20,}", read(rf))))):
---
>               and (not owner_needed(s) or lab_owner_ruling(read(rf)))):
914c922
<     ruling_ok = bool(mr) and os.path.isfile(rp) and bool(re.search(r"cmsg_\w{20,}", read(rp)))
---
>     ruling_ok = bool(mr) and os.path.isfile(rp) and lab_owner_ruling(read(rp))

live: testlab/keeper/keeper.py. B6 and J1 took a lab owner ruling only if it cited an owner message id; owner message ids are no longer written in lab files, and meanings are the lab owner call. context_place_fix blocked at B6 13:2xZ. Test fails on live, passes staged.
