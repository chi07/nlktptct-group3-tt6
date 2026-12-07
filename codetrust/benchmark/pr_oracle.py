"""Reference annotations for scoring. Do not use in snapshot construction."""

KINDS = (
    "missing_steps", "redundant_steps", "underspecification", "lacking_domain_knowledge",
    "wrong_action_operation", "wrong_operand_value", "wrong_execution_flow",
)
TARGETS = (
    ("record(log, reference)",),
    ("record(log, reference)",),
    ("return reference[:8]",),
    ("return year % 4 == 0",),
    ("return min(values)",),
    ("return quantity >=",),
    ("record(log, reference)", "if not reference:"),
    ("reference = reference.strip()", "record(log, reference)", "return reference"),
    ("return quantity >=",),
    ("if not reference:", "raise ValueError", "record(log, reference)"),
)


def annotate(case_id, files):
    index = (int(case_id.split("-")[1]) - 1) % len(TARGETS)
    service = next(file for file in files if file["path"].endswith("/service.py"))
    links = {
        (0, service["path"], number)
        for number, line in enumerate(service["content"].splitlines(), 1)
        if any(target in line for target in TARGETS[index])
    }
    assert links, case_id
    return (KINDS[index] if index < len(KINDS) else None), links
