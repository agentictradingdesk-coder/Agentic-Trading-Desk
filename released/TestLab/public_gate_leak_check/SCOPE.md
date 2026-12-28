# public_gate_leak_check: scope

## Job
Check, through the public read-only gate on this Mac (http://127.0.0.1:8763), that every allowed page and data answer is served and that nothing private leaks, "no machine path, owner name, email, message id or key in any answer" and "the chat door is closed", writing one row per finding (route, status, finding, where, with the match masked) in leak_report.tsv plus a PASS or FAIL line, within max_req requests (the ask, Job and Output).

## Not its job
- Changing a gate rule: "It changes no gate rule. It only reports" (the ask, Not its job).
- Stopping the tunnel: a leak "means the tunnel is stopped ... until it is fixed" (the ask, Who uses it), and the ask's Lessons line says it "never stops the tunnel itself".
- Testing through Cloudflare or the internet: "It does not test through Cloudflare or the internet. It calls the gate on this Mac at 127.0.0.1:8763" (the ask).
- Judging the page content: "It does not judge the page content" (the ask).
- Checking UI2 itself on 8762: "8762 is not a gate ... this check must never pass it" (the ask, Example 3), so such a gate address is refused.
- Keeping its own copy of the allowed lists: "read from the gate's code each run, never copied into the tool" (the ask, Never recompute).
- Sending anything but GET: "GET only; no POST, no key ever sent" (the ask, Meanings decided).

## Who calls it
- Scribe, "after every UI2 release and every gate change, and hourly in the lab's checks" (the ask, Who uses it), to decide whether the public tunnel stays up: "A leak or an open chat door means the tunnel is stopped (launchctl bootout com.volat.screens_tunnel) until it is fixed" (the ask).
