"""Extract selected inline Python signatures from pinned wheels without importing them."""
import argparse
import ast
import hashlib
import json
import zipfile
from pathlib import Path

import apikb

OUTPUT = Path(__file__).with_name("apikb") / "vendor.json"
SOURCES = {
    "fastapi": ("0.115.0", {
        "FastAPI": ("applications", "FastAPI.__init__"),
        "HTTPException": ("exceptions", "HTTPException.__init__"),
        "Depends": ("param_functions", "Depends"),
        "Query": ("param_functions", "Query"),
        "Header": ("param_functions", "Header"),
        "Body": ("param_functions", "Body"),
    }),
    "psycopg": ("3.2.1", {
        "connect": ("connection", "Connection.connect"),
        "Connection.connect": ("connection", "Connection.connect"),
        "conninfo.make_conninfo": ("conninfo", "make_conninfo"),
        "conninfo.conninfo_to_dict": ("conninfo", "conninfo_to_dict"),
        "sql.SQL": ("sql", "SQL.__init__"),
        "sql.Placeholder": ("sql", "Placeholder.__init__"),
    }),
}


def parameters(args):
    pos = args.posonlyargs + args.args
    for i, arg in enumerate(pos):
        if i == 0 and arg.arg in ("self", "cls"):
            continue
        yield [arg.arg, "pos_only" if i < len(args.posonlyargs) else "pos_or_kw",
               i < len(pos) - len(args.defaults)]
    if args.vararg:
        yield [args.vararg.arg, "var_pos", False]
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        yield [arg.arg, "kw_only", default is None]
    if args.kwarg:
        yield [args.kwarg.arg, "var_kw", False]


def extract(folder):
    data = {}
    for package, (version, targets) in SOURCES.items():
        wheel = folder / f"{package}-{version}-py3-none-any.whl"
        signatures = {}
        with zipfile.ZipFile(wheel) as archive:
            for name, (module, symbol) in targets.items():
                source = f"{package}/{module}.py"
                node = ast.parse(archive.read(source))
                for part in symbol.split("."):
                    node, = [n for n in node.body if getattr(n, "name", "") == part]
                signatures[package+"."+name] = {
                    "source": f"{source}#L{node.lineno}", "args": list(parameters(node.args))}
        data[package] = dict(version=version, sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),
                             signatures=signatures)
    return data


def check(path, source, versions):
    entries = []
    for package, data in json.loads(OUTPUT.read_text()).items():
        if versions.get(package) != data["version"]:
            raise ValueError(f"Expected {package}=={data['version']}")
        for name, sig in data["signatures"].items():
            entries.append(dict(id=f"{name}@{data['version']}", qualname=name,
                                description=name, source_url=f"https://pypi.org/project/{package}/{data['version']}/",
                                params=[dict(name=n, kind=k, required=r) for n,k,r in sig["args"]], rules=[]))
    kb = dict(entries=entries, target_pythons=["3.12"])
    return apikb.verify_file(path, source, pythons=["3.12"], kb=kb)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheels", type=Path, help="Regenerate KB from local wheels")
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    if args.wheels:
        OUTPUT.write_text(json.dumps(extract(args.wheels), indent=1) + "\n")
    elif args.file:
        versions = {name: spec[0] for name, spec in SOURCES.items()}
        print(json.dumps({"assumed_versions": versions, "binding_only": True,
                          "result": check(str(args.file), args.file.read_text(), versions)}, ensure_ascii=False, indent=2))
    else:
        parser.error("Supply a Python file or --wheels")
