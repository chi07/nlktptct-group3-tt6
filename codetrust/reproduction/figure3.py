"""Executable model of Figure 3 using an in-memory filesystem.

The paper leaves the naming rule underspecified. The repaired version uses
an explicit illustrative clarification: append _1, _2, ... to the destination.
These semantics model a rename that replaces the destination.
"""


def buggy_copy(files, source, destination):
    if destination in files:
        files[destination] = files.pop(source)
    files[destination] = files[source]
    return destination


def clarified_copy(files, source, destination):
    content = files[source]
    candidate = destination
    suffix = 1
    while candidate in files:
        candidate = f"{destination}_{suffix}"
        suffix += 1
    files[candidate] = content
    return candidate


def compare(files, source, destination):
    """Run both implementations on separate snapshots of a flat namespace."""
    if not source or not destination or source == destination or source not in files:
        raise ValueError("Provide distinct nonempty names and an existing source")
    results = {}
    for fn in (buggy_copy, clarified_copy):
        state = files.copy()
        try:
            target = fn(state, source, destination)
        except KeyError:
            target = None
        preserved = all(k in state and state[k] == v for k, v in files.items())
        valid = (preserved and target is not None and target not in files
                 and state == {**files, target: files[source]})
        results[fn.__name__] = dict(after=state, target=target, contract_ok=valid)
    return results


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="a")
    parser.add_argument("--destination", default="b")
    parser.add_argument("--files", type=json.loads, default='{"a":"new","b":"old","b_1":"keep"}')
    args = parser.parse_args()
    if not isinstance(args.files, dict):
        parser.error("--files must be a JSON object")
    try:
        result = compare(args.files, args.source, args.destination)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(dict(before=args.files, **result), indent=2, ensure_ascii=False))
    if not result["clarified_copy"]["contract_ok"]:
        raise SystemExit(1)
