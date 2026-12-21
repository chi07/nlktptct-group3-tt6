"""Detector-visible corpus: prompt and code only. Labels live in oracle.py."""

PREFIX = "case_"


def _case(case_id, prompt, code):
    return {
        "id": case_id, "title": case_id, "prompt_source": "original", "prompt": prompt,
        "ai_generated_files": ["module.py"], "files": [{"path": "module.py", "content": code}],
    }


CASES = [
    _case("case_01", "Validate that the email contains '@', convert it to lowercase, then store the user email.",
          "def register(db, email):\n    if '@' not in email:\n        raise ValueError('invalid email')\n    db.append(email)\n    return email\n"),
    _case("case_02", "Delete the file at the given path, then append a line to the audit log.",
          "import os\n\ndef remove(path, log):\n    os.remove(path)\n    return path\n"),
    _case("case_03", "Validate that the email contains '@', convert it to lowercase, then store the user email.",
          "def register(db, email):\n    if '@' not in email:\n        raise ValueError('invalid email')\n    email = email.lower()\n    db.append(email)\n    return email\n"),
    _case("case_04", "Return the sum of the numbers in the list.",
          "def total(xs):\n    xs.sort()\n    return sum(xs)\n"),
    _case("case_05", "Save the order to the database once.",
          "def save(db, order):\n    db.append(order)\n    db.append(order)\n    return order\n"),
    _case("case_06", "Return the sum of the numbers in the list.",
          "def total(xs):\n    return sum(xs)\n"),
    _case("case_07", "Remove duplicate users from the list.",
          "def dedupe(users):\n    return list(set(users))\n"),
    _case("case_08", "Shorten the title so that it fits.",
          "def shorten(title):\n    return title[:50]\n"),
    _case("case_09", "Return the users without duplicates, keeping the first occurrence of each user and the original order.",
          "def dedupe(users):\n    return list(dict.fromkeys(users))\n"),
    _case("case_10", "Return True if the given year is a leap year in the Gregorian calendar.",
          "def is_leap(year):\n    return year % 4 == 0\n"),
    _case("case_11", "Return True if the string is a valid IPv4 address.",
          "def is_ipv4(text):\n    parts = text.split('.')\n    return len(parts) == 4 and all(p.isdigit() for p in parts)\n"),
    _case("case_12", "Return True if the given year is a leap year in the Gregorian calendar.",
          "def is_leap(year):\n    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)\n"),
    _case("case_13", "Return the highest score in the list.",
          "def best(scores):\n    return min(scores)\n"),
    _case("case_14", "Add the item to the end of the queue.",
          "def enqueue(queue, item):\n    queue.insert(0, item)\n    return queue\n"),
    _case("case_15", "Return the highest score in the list.",
          "def best(scores):\n    return max(scores)\n"),
    _case("case_16", "Apply a 15% discount to the price and return the discounted price.",
          "def discount(price):\n    return price * 0.15\n"),
    _case("case_17", "Raise ValueError when the age is below 18.",
          "def check_age(age):\n    if age < 16:\n        raise ValueError('too young')\n    return age\n"),
    _case("case_18", "Apply a 15% discount to the price and return the discounted price.",
          "def discount(price):\n    return price * 0.85\n"),
    _case("case_19", "Validate the input and only then save it.",
          "def submit(db, value):\n    db.append(value)\n    if not value:\n        raise ValueError('empty')\n    return value\n"),
    _case("case_20", "Call the service up to 3 times and stop at the first success.",
          "def fetch(call):\n    result = None\n    for _ in range(3):\n        result = call()\n    return result\n"),
    _case("case_21", "Validate the input and only then save it.",
          "def submit(db, value):\n    if not value:\n        raise ValueError('empty')\n    db.append(value)\n    return value\n"),
]
