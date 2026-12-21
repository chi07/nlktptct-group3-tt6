"""Reference labels for cases_s03x.py. Never pass this module's data to a detector.

Locked by SHA-256 in reports/s03x/oracle_lock.json before the first model run; the runner refuses
to score the extension if the hashes differ.
"""

ORACLE_X = {
    # missing_steps
    "case_22": {"label": "positive", "kind": "missing_steps", "marker": "return name", "why": "lowercase step absent"},
    "case_23": {"label": "positive", "kind": "missing_steps", "marker": "order.status = 'paid'", "why": "receipt email step absent"},
    "case_24": {"label": "positive", "kind": "missing_steps", "marker": "return data", "why": "file is never closed"},
    "case_25": {"label": "positive", "kind": "missing_steps", "marker": "celsius * 9 / 5 + 32", "why": "rounding to one decimal absent"},
    "case_26": {"label": "negative", "kind": "missing_steps"},
    "case_27": {"label": "negative", "kind": "missing_steps"},
    # redundant_steps
    "case_28": {"label": "positive", "kind": "redundant_steps", "marker": "log.sort()", "why": "sort is not requested and reorders the log"},
    "case_29": {"label": "positive", "kind": "redundant_steps", "marker": "print(user.name)", "why": "printing is not requested"},
    "case_30": {"label": "positive", "kind": "redundant_steps", "marker": "counter['updated_at']", "why": "timestamp write is not requested"},
    "case_31": {"label": "positive", "kind": "redundant_steps", "marker": "mailer.send(admin_email", "why": "admin notification is not requested"},
    "case_32": {"label": "negative", "kind": "redundant_steps"},
    "case_33": {"label": "negative", "kind": "redundant_steps"},
    # underspecification
    "case_34": {"label": "positive", "kind": "underspecification", "marker": "round(price)", "why": "number of decimals and rounding mode unspecified"},
    "case_35": {"label": "positive", "kind": "underspecification", "marker": "full_name.split(' ', 1)", "why": "name order, middle names and single names unspecified"},
    "case_36": {"label": "positive", "kind": "underspecification", "marker": "number * 10", "why": "page size and page numbering unspecified"},
    "case_37": {"label": "positive", "kind": "underspecification", "marker": "key=lambda e: e.name", "why": "direction, case handling and name part unspecified"},
    "case_38": {"label": "negative", "kind": "underspecification"},
    "case_39": {"label": "negative", "kind": "underspecification"},
    # lacking_domain_knowledge
    "case_40": {"label": "positive", "kind": "lacking_domain_knowledge", "marker": "sum(digits) % 10", "why": "Luhn doubling of every second digit missing"},
    "case_41": {"label": "positive", "kind": "lacking_domain_knowledge", "marker": "return days[month - 1]", "why": "February in leap years missing"},
    "case_42": {"label": "positive", "kind": "lacking_domain_knowledge", "marker": "text.isdigit()", "why": "check digit and final X missing"},
    "case_43": {"label": "positive", "kind": "lacking_domain_knowledge", "marker": "return a + b > c", "why": "only one of three triangle inequalities"},
    "case_44": {"label": "negative", "kind": "lacking_domain_knowledge"},
    "case_45": {"label": "negative", "kind": "lacking_domain_knowledge"},
    # wrong_action_operation
    "case_46": {"label": "positive", "kind": "wrong_action_operation", "marker": "sum(scores) * len(scores)", "why": "multiplies instead of dividing"},
    "case_47": {"label": "positive", "kind": "wrong_action_operation", "marker": "cart.append(item)", "why": "appends instead of removing"},
    "case_48": {"label": "positive", "kind": "wrong_action_operation", "marker": "word.lower()", "why": "lowercase instead of uppercase"},
    "case_49": {"label": "positive", "kind": "wrong_action_operation", "marker": "set(first) | set(second)", "why": "union instead of intersection"},
    "case_50": {"label": "negative", "kind": "wrong_action_operation"},
    "case_51": {"label": "negative", "kind": "wrong_action_operation"},
    # wrong_operand_value
    "case_52": {"label": "positive", "kind": "wrong_operand_value", "marker": "len(password) >= 8", "why": "8 instead of 12"},
    "case_53": {"label": "positive", "kind": "wrong_operand_value", "marker": "net * 1.01", "why": "1% instead of 10%"},
    "case_54": {"label": "positive", "kind": "wrong_operand_value", "marker": "seconds * 100", "why": "100 instead of 1000"},
    "case_55": {"label": "positive", "kind": "wrong_operand_value", "marker": "items[-2:]", "why": "two items instead of three"},
    "case_56": {"label": "negative", "kind": "wrong_operand_value"},
    "case_57": {"label": "negative", "kind": "wrong_operand_value"},
    # wrong_execution_flow
    "case_58": {"label": "positive", "kind": "wrong_execution_flow", "marker": "conn.close()", "why": "close is skipped when the query raises"},
    "case_59": {"label": "positive", "kind": "wrong_execution_flow", "marker": "found = n", "why": "no stop at the first even number"},
    "case_60": {"label": "positive", "kind": "wrong_execution_flow", "marker": "upload(path + '.gz')", "why": "uploads before compressing"},
    "case_61": {"label": "positive", "kind": "wrong_execution_flow", "marker": "if response.status == 503:", "why": "stops on 503 instead of retrying"},
    "case_62": {"label": "negative", "kind": "wrong_execution_flow"},
    "case_63": {"label": "negative", "kind": "wrong_execution_flow"},
}
