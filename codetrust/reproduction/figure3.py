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
