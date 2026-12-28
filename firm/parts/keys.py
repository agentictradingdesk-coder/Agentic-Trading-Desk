"""Signatures of people. Each has a key of their own that only opens with a passphrase only they know. An agent can ask for a signature, and never give one.

The keys lie outside of the desk's folder, in ~/.desk_keys (or where DESK_KEYS says). The work is done by openssl, which is on every Mac and every Linux.
"""
import base64
import os
import re
import shutil
import subprocess
import tempfile

from keeper.work import Refused


class NoKey(Refused):
    """This cannot be signed."""


def place(firm, person):
    folder = os.path.expanduser(os.environ.get("DESK_KEYS") or "~/.desk_keys")
    return os.path.join(folder, re.sub(r"\W+", "_", firm.lower()).strip("_"), re.sub(r"\W+", "_", person.lower()).strip("_") + ".key")


def openssl(*args, secret=None, **more):
    """runs openssl. Without secret it asks the person itself, in their terminal: the passphrase never comes by here"""
    if not shutil.which("openssl"):
        raise NoKey("This computer has no openssl. On Windows it comes with Git.")
    env = {**os.environ, "DESK_SECRET": secret} if secret is not None else None
    return subprocess.run(["openssl", *args], env=env, **{"capture_output": secret is not None, **more})


def make(firm, person, secret=None):
    """a new key. Gives back the public half, which goes into the record"""
    path = place(firm, person)
    if os.path.exists(path):
        raise NoKey(f"{person} has a key already: {path}")
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    old = os.umask(0o077)
    try:
        r = openssl("genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-aes-256-cbc", *(["-pass", "env:DESK_SECRET"] if secret is not None else []), "-out", path, secret=secret)
    finally:
        os.umask(old)
    if r.returncode or not os.path.isfile(path) or not os.path.getsize(path):
        if os.path.exists(path):
            os.unlink(path)
        raise NoKey("No key was made. The passphrase needs at least four letters, twice the same.")
    return public(firm, person, secret)


def public(firm, person, secret=None):
    path = place(firm, person)
    if not os.path.isfile(path):
        raise NoKey(f"{person} has no key on this computer. First: python3 desk.py key {person}")
    r = openssl("pkey", "-in", path, *(["-passin", "env:DESK_SECRET"] if secret is not None else []), "-pubout", secret=secret, stdout=subprocess.PIPE, **({"stderr": subprocess.PIPE, "capture_output": False} if secret is not None else {"capture_output": False}))
    if r.returncode:
        raise NoKey("The passphrase was not right.")
    return r.stdout.decode()


def sign(firm, person, text, secret=None):
    """the signature under a text"""
    path = place(firm, person)
    if not os.path.isfile(path):
        raise NoKey(f"{person} has no key on this computer. First: python3 desk.py key {person}")
    with tempfile.TemporaryDirectory() as t:
        with open(os.path.join(t, "text"), "wb") as fh:
            fh.write(text.encode())
        r = openssl("dgst", "-sha256", "-sign", path, *(["-passin", "env:DESK_SECRET"] if secret is not None else []), "-out", os.path.join(t, "signed"), os.path.join(t, "text"), secret=secret)
        if r.returncode or not os.path.isfile(os.path.join(t, "signed")) or not os.path.getsize(os.path.join(t, "signed")):
            raise NoKey("The passphrase was not right. Nothing was signed.")
        with open(os.path.join(t, "signed"), "rb") as fh:
            return base64.b64encode(fh.read()).decode()


def right(public_key, text, signature):
    """was this text signed with the key that belongs to this public half?"""
    with tempfile.TemporaryDirectory() as t:
        try:
            for name, data in (("pub", public_key.encode()), ("text", text.encode()), ("signed", base64.b64decode(signature, validate=True))):
                with open(os.path.join(t, name), "wb") as fh:
                    fh.write(data)
        except ValueError:
            return False
        return openssl("dgst", "-sha256", "-verify", os.path.join(t, "pub"), "-signature", os.path.join(t, "signed"), os.path.join(t, "text"), secret="").returncode == 0
