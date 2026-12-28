"""uc_guard.py (UI_CHAT V1_3, UI seat): who may talk to the runner. Pure functions on header dicts.
The runner listens on 127.0.0.1 only; on top of that: Host must be ours (stops DNS rebinding), Origin must be exactly the UI2 origin, a per-start token must match."""
import hmac

KEY_VARS = ('ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN')


def refuse_if_api_key(env):
    """'' when fine, else the sentence to print: the chat runs on the owner's own login, never on an API key"""
    for k in KEY_VARS:
        if env.get(k):
            return '%s is set: the chat runs on your own Claude login only. Unset it and start again.' % k
    return ''


def allowed(method, headers, port, ui_origin, token):
    """(ok, why). headers: lower-case keys. GET /state needs only Host and Origin; everything else also needs the token (checked by the caller via has_token)."""
    h = {k.lower(): v for k, v in headers.items()}
    if h.get('host') not in ('127.0.0.1:%d' % port, 'localhost:%d' % port):
        return False, 'bad host'
    origin = h.get('origin')
    if method == 'POST' and origin != ui_origin:
        return False, 'bad origin'
    if origin is not None and origin != ui_origin:
        return False, 'bad origin'
    return True, 'ok'


def has_token(headers, token):
    got = {k.lower(): v for k, v in headers.items()}.get('x-uc-token', '')
    return bool(token) and hmac.compare_digest(got.encode(), token.encode())
