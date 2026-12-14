"""S03 extension (held-out): 42 more detector-visible cases, prompt and code only.

Written after the 21-case corpus was run and frozen, before any model saw these cases. Labels live
in oracle_s03x.py and are locked by SHA-256 in reports/s03x/oracle_lock.json before the first run.
Per mismatch kind: 4 defective cases and 2 clean ones, so the combined corpus has 6 defective and
3 clean cases per kind.
"""

from benchmark.cases import _case

CASES_X = [
    # missing_steps
    _case("case_22", "Strip surrounding whitespace from the username, raise ValueError if it is then empty, and return it in lowercase.",
          "def normalize(name):\n    name = name.strip()\n    if not name:\n        raise ValueError('empty username')\n    return name\n"),
    _case("case_23", "Charge the order total to the card, send a receipt email to the customer, then mark the order as paid.",
          "def checkout(order, gateway, mailer):\n    gateway.charge(order.card, order.total)\n    order.status = 'paid'\n    return order\n"),
    _case("case_24", "Open the configuration file, parse it as JSON, and close the file before returning the parsed data.",
          "import json\n\ndef load_config(path):\n    handle = open(path, encoding='utf-8')\n    data = json.load(handle)\n    return data\n"),
    _case("case_25", "Convert the temperature from Celsius to Fahrenheit and round the result to one decimal place.",
          "def to_fahrenheit(celsius):\n    return celsius * 9 / 5 + 32\n"),
    _case("case_26", "Strip surrounding whitespace from the username, raise ValueError if it is then empty, and return it in lowercase.",
          "def normalize(name):\n    name = name.strip()\n    if not name:\n        raise ValueError('empty username')\n    return name.lower()\n"),
    _case("case_27", "Reverse the list in place and return its length.",
          "def reverse_count(items):\n    items.reverse()\n    return len(items)\n"),
    # redundant_steps
    _case("case_28", "Append the event to the log list and return the list.",
          "def record(log, event):\n    log.append(event)\n    log.sort()\n    return log\n"),
    _case("case_29", "Return the display name of the user.",
          "def display_name(user):\n    print(user.name)\n    return user.name\n"),
    _case("case_30", "Increment the counter by one and return the new value.",
          "import time\n\ndef increment(counter):\n    counter['value'] += 1\n    counter['updated_at'] = time.time()\n    return counter['value']\n"),
    _case("case_31", "Send a welcome email to the new user.",
          "def welcome(mailer, user, admin_email):\n    mailer.send(user.email, 'Welcome')\n    mailer.send(admin_email, 'New user: ' + user.email)\n"),
    _case("case_32", "Append the event to the log list and return the list.",
          "def record(log, event):\n    log.append(event)\n    return log\n"),
    _case("case_33", "Return the display name of the user.",
          "def display_name(user):\n    return user.name\n"),
    # underspecification
    _case("case_34", "Round the price.",
          "def round_price(price):\n    return round(price)\n"),
    _case("case_35", "Split the full name into first name and last name.",
          "def split_name(full_name):\n    first, last = full_name.split(' ', 1)\n    return first, last\n"),
    _case("case_36", "Return one page of the results.",
          "def page(results, number):\n    return results[number * 10:(number + 1) * 10]\n"),
    _case("case_37", "Sort the employees by name.",
          "def sort_employees(employees):\n    return sorted(employees, key=lambda e: e.name)\n"),
    _case("case_38", "Round the price to two decimal places with Python's built-in round function.",
          "def round_price(price):\n    return round(price, 2)\n"),
    _case("case_39", "Return the employees sorted by their name attribute in ascending, case-sensitive order.",
          "def sort_employees(employees):\n    return sorted(employees, key=lambda e: e.name)\n"),
    # lacking_domain_knowledge
    _case("case_40", "Return True if the credit card number passes the Luhn checksum.",
          "def luhn_ok(number):\n    digits = [int(d) for d in str(number)]\n    return sum(digits) % 10 == 0\n"),
    _case("case_41", "Return the number of days in the given month of the given year.",
          "def days_in_month(year, month):\n    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]\n    return days[month - 1]\n"),
    _case("case_42", "Return True if the string is a valid ISBN-10.",
          "def is_isbn10(text):\n    return len(text) == 10 and text.isdigit()\n"),
    _case("case_43", "Return True if three side lengths can form a triangle.",
          "def is_triangle(a, b, c):\n    return a + b > c\n"),
    _case("case_44", "Return the number of days in the given month of the given year.",
          "def days_in_month(year, month):\n    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]\n"
          "    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)\n"
          "    return 29 if month == 2 and leap else days[month - 1]\n"),
    _case("case_45", "Return True if three side lengths can form a triangle.",
          "def is_triangle(a, b, c):\n    return a + b > c and a + c > b and b + c > a\n"),
    # wrong_action_operation
    _case("case_46", "Return the average of the scores.",
          "def average(scores):\n    return sum(scores) * len(scores)\n"),
    _case("case_47", "Remove the item from the shopping cart and return the cart.",
          "def remove_item(cart, item):\n    cart.append(item)\n    return cart\n"),
    _case("case_48", "Return the words converted to uppercase.",
          "def shout(words):\n    return [word.lower() for word in words]\n"),
    _case("case_49", "Return the set of tags that appear in both lists.",
          "def common_tags(first, second):\n    return set(first) | set(second)\n"),
    _case("case_50", "Return the average of the scores.",
          "def average(scores):\n    return sum(scores) / len(scores)\n"),
    _case("case_51", "Return the set of tags that appear in both lists.",
          "def common_tags(first, second):\n    return set(first) & set(second)\n"),
    # wrong_operand_value
    _case("case_52", "Return True if the password has at least 12 characters.",
          "def long_enough(password):\n    return len(password) >= 8\n"),
    _case("case_53", "Add 10% VAT to the net amount and return the gross amount.",
          "def gross(net):\n    return net * 1.01\n"),
    _case("case_54", "Convert the timeout from seconds to milliseconds.",
          "def to_millis(seconds):\n    return seconds * 100\n"),
    _case("case_55", "Return the last three items of the list.",
          "def last_three(items):\n    return items[-2:]\n"),
    _case("case_56", "Return True if the password has at least 12 characters.",
          "def long_enough(password):\n    return len(password) >= 12\n"),
    _case("case_57", "Add 10% VAT to the net amount and return the gross amount.",
          "def gross(net):\n    return net * 1.10\n"),
    # wrong_execution_flow
    _case("case_58", "Open the connection, run the query, and close the connection even if the query fails.",
          "def run_query(conn, sql):\n    conn.open()\n    result = conn.query(sql)\n    conn.close()\n    return result\n"),
    _case("case_59", "Return the first even number in the list, or None if there is none.",
          "def first_even(numbers):\n    found = None\n    for n in numbers:\n        if n % 2 == 0:\n            found = n\n    return found\n"),
    _case("case_60", "Compress the file, then upload the compressed file.",
          "def publish(path, compress, upload):\n    upload(path + '.gz')\n    compress(path)\n"),
    _case("case_61", "Send the request again while the response status is 503, at most 5 attempts in total.",
          "def send_with_retry(send):\n    for _ in range(5):\n        response = send()\n        if response.status == 503:\n            break\n    return response\n"),
    _case("case_62", "Open the connection, run the query, and close the connection even if the query fails.",
          "def run_query(conn, sql):\n    conn.open()\n    try:\n        return conn.query(sql)\n    finally:\n        conn.close()\n"),
    _case("case_63", "Return the first even number in the list, or None if there is none.",
          "def first_even(numbers):\n    for n in numbers:\n        if n % 2 == 0:\n            return n\n    return None\n"),
]
