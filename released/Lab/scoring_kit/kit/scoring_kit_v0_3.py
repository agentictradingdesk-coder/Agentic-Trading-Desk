"""Score stored forecasts with the anchor or onset card."""
import argparse
from contextlib import ExitStack
import hashlib
import importlib
import json
from pathlib import Path
import re
import sys

# Also support python -I -B from an arbitrary working directory.
HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME))
from release_support import (DEFAULT, Refusal, canonical, check_home, check_question,
                             digest, dump, gate, new_output, read_run, runtime_modules, settings)


def card_plugin(card):
    if not re.fullmatch("[a-z][a-z0-9_]*", card) or not (HOME/"scorecards"/(card+".py")).is_file():
        raise Refusal("CARD_NAME", "unknown scoring card")
    mod = importlib.import_module("scorecards."+card)
    if not all(hasattr(mod, name) for name in ("INPUTS","FORMATS","QUESTION","evaluate")):
        raise RuntimeError("module does not implement a scorecard")
    return mod


def run(card, cases, pred, out, tape=None, *, config):
    release, versions = check_home()
    gate_sha = gate(config)
    if out.exists() or out.is_symlink():
        raise Refusal("OUTPUT_EXISTS", str(out))
    plugin = card_plugin(card)
    from input_contract import inspect_parquet
    from report import write_report
    paths = {"cases":cases,"pred":pred}
    if tape is not None:
        paths["tape"] = tape
    if paths.keys() != plugin.INPUTS.keys():
        raise Refusal("INPUT_ROSTER", "expected "+", ".join(plugin.INPUTS))
    with ExitStack() as stack:
        try:
            streams = {k:stack.enter_context(path.open("rb")) for k,path in paths.items()}
        except (FileNotFoundError, IsADirectoryError, PermissionError) as exc:
            raise Refusal("INPUT", str(exc)) from exc
        for k, f in streams.items():
            inspect_parquet(f, *plugin.INPUTS[k], config["seal"])
        inputs = {}
        for k, f in streams.items():
            f.seek(0)
            inputs[k] = hashlib.file_digest(f,"sha256").hexdigest()
            f.seek(0)
        scores,tables,meta,columns = plugin.evaluate(streams["cases"], streams["pred"], streams.get("tape"), config["seal"])
        for k, f in streams.items():
            f.seek(0)
            if hashlib.file_digest(f,"sha256").hexdigest() != inputs[k] or digest(paths[k]) != inputs[k]:
                raise Refusal("INPUT_CHANGED", k)
    check_question(plugin.QUESTION, meta.get("question"))
    if set(tables) != plugin.FORMATS.keys():
        raise RuntimeError("card output roster mismatch")
    new_output(out)
    scores.to_csv(out/"SCORES.tsv", sep="\t", index=False, mode="x")
    for label, table in tables.items():
        if not re.fullmatch("[A-Z][A-Z_0-9]*", label) or label == "SCORES":
            raise RuntimeError(f"invalid output table name {label}")
        fmt = plugin.FORMATS[label]
        if fmt == "parquet":
            with (out/(label+".parquet")).open("xb") as f:
                table.to_parquet(f,index=False)
        elif fmt == "tsv":
            table.to_csv(out/(label+".tsv"),sep="\t",index=False,mode="x")
        else:
            raise RuntimeError(f"invalid output format {fmt}")
    write_report(out,scores,tables,meta,columns)
    if check_home()[0] != release or digest(config["path"]) != config["sha256"]:
        raise Refusal("CONFIG_CHANGED","code or settings changed during run")
    modules = runtime_modules()
    identity = dict(card=card,release_sha256=release,settings_sha256=config["sha256"],
                    seal_exclusive=config["seal"],input_sha256=inputs,gate_at_start_sha256=gate_sha,
                    python=sys.version.split()[0],python_sha256=digest(sys.executable),
                    packages=versions,modules_sha256=modules)
    run_id = canonical(identity)
    with (out/"LEDGER.jsonl").open("x") as f:
        f.write(json.dumps(dict(run_id=run_id,card=card,units=meta["units"]))+"\n")
    receipt = dict(**meta,**identity,format=2,run_id=run_id,
                   outputs={p.name:digest(p) for p in sorted(out.iterdir())})
    receipt["receipt_sha256"] = canonical(receipt)
    # Publish the fully serialized marker atomically after all payloads.
    temp = out/".complete.tmp"
    dump(temp, receipt)
    temp.replace(out/"COMPLETE.json")
    return receipt


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal("ARGUMENT", message)


def main():
    parser = Parser(description=__doc__)
    parser.add_argument("--settings",type=Path,default=DEFAULT)
    subs = parser.add_subparsers(dest="command",required=True)
    subs.add_parser("check")
    sc = subs.add_parser("run")
    sc.add_argument("--card",required=True)
    for name in ("cases","pred","tape","out"):
        sc.add_argument("--"+name,type=Path,required=name!="tape")
    rd = subs.add_parser("read")
    rd.add_argument("--out",required=True,type=Path)
    for name in ("selftest","units","replay"):
        cmd = subs.add_parser(name)
        cmd.add_argument("--out",type=Path,required=True)
        if name == "replay":
            cmd.add_argument("--plants",type=Path,required=True)
    args = parser.parse_args()
    check_home()
    config = settings(args.settings)
    if args.command == "check":
        for name in ("anchor","onset"):
            card_plugin(name)
        print("OK scoring_kit_v0_3")
    elif args.command == "run":
        data = run(args.card,args.cases,args.pred,args.out,args.tape,config=config)
        print("COMPLETE",data["run_id"],args.out)
    elif args.command == "read":
        read_run(args.out)
        print((args.out/"REPORT.md").read_text())
    else:
        gate(config)
        if args.command == "replay":
            from verify_offer_application import replay
            replay(args.out,args.plants,config)
        else:
            from planted_tests import selftest
            selftest(args.out,config)


if __name__ == "__main__":
    try:
        main()
    except Refusal as exc:
        print("REFUSED",exc.code,str(exc).replace("\n"," ")[:600],file=sys.stderr)
        sys.exit(2)
    except Exception as exc:
        print("FAILED",type(exc).__name__,str(exc).replace("\n"," ")[:600],file=sys.stderr)
        sys.exit(3)
