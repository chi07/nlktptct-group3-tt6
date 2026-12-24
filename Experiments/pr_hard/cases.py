"""Twelve harder synthetic PRs: longer modules, look-alike helpers, subtle defects.

Each case: criterion, module path, head source, defect kind (None = clean) and the
substrings whose lines form the oracle evidence. Written by the team on 23/12/2026
before any reviewer or agent saw the set.
"""

HELPERS = '''

def _clamp(value: int, low: int, high: int) -> int:
    if value < low:
        return low
    if value > high:
        return high
    return value


def _percent(amount_cents: int, rate: int) -> int:
    return amount_cents * rate // 100


def _is_blank(text: str) -> bool:
    return not text or not text.strip()
'''

CASES = [
    dict(id="h01", group="boundary", path="shop/pricing.py", kind="wrong_operand_value",
         prompt="Orders of 100.00 or more get a 5% discount and orders of 500.00 or more get 10% instead; amounts are in cents.",
         evidence=["if subtotal_cents > 50000:"],
         source='''"""Pricing rules for checkout."""

SHIPPING_FREE_FROM = 30000


def shipping_fee(subtotal_cents: int) -> int:
    if subtotal_cents >= SHIPPING_FREE_FROM:
        return 0
    return 1500


def discount_rate(subtotal_cents: int) -> int:
    if subtotal_cents > 50000:
        return 10
    if subtotal_cents >= 10000:
        return 5
    return 0


def loyalty_bonus(points: int) -> int:
    if points >= 1000:
        return 2
    return 0


def total(subtotal_cents: int, points: int = 0) -> int:
    rate = _clamp(discount_rate(subtotal_cents) + loyalty_bonus(points), 0, 12)
    return subtotal_cents - _percent(subtotal_cents, rate) + shipping_fee(subtotal_cents)
''' + HELPERS),
    dict(id="h02", group="boundary", path="shop/refunds.py", kind=None,
         prompt="A refund is allowed when it is requested within 30 days of purchase, counting day 30 itself, and the item is not marked final sale.",
         evidence=["return days <= REFUND_DAYS and not final_sale"],
         source='''"""Refund eligibility."""

REFUND_DAYS = 30
EXCHANGE_DAYS = 45


def days_between(bought_day: int, request_day: int) -> int:
    return request_day - bought_day


def can_exchange(bought_day: int, request_day: int) -> bool:
    return days_between(bought_day, request_day) < EXCHANGE_DAYS


def can_refund(bought_day: int, request_day: int, final_sale: bool) -> bool:
    days = days_between(bought_day, request_day)
    if days < 0:
        return False
    return days <= REFUND_DAYS and not final_sale


def restocking_fee(price_cents: int, opened: bool) -> int:
    return _percent(price_cents, 15) if opened else 0
''' + HELPERS),
    dict(id="h03", group="indexing", path="shop/listing.py", kind="wrong_operand_value",
         prompt="page(items, number, size) returns the items of the 1-based page `number`; the last page may be shorter and pages past the end are empty.",
         evidence=["start = number * size"],
         source='''"""Product listing helpers."""


def page_count(total: int, size: int) -> int:
    if size <= 0:
        raise ValueError("size must be positive")
    return (total + size - 1) // size


def page(items: list, number: int, size: int) -> list:
    if number < 1 or size <= 0:
        raise ValueError("invalid page request")
    start = number * size
    return items[start:start + size]


def window(items: list, center: int, radius: int) -> list:
    low = _clamp(center - radius, 0, len(items))
    return items[low:center + radius + 1]


def first_page(items: list, size: int) -> list:
    return items[:size]
''' + HELPERS),
    dict(id="h04", group="logic", path="shop/orders.py", kind="wrong_execution_flow",
         prompt="Only an admin or the order owner may cancel an order, and an order that is already cancelled can never be cancelled again.",
         evidence=["if is_admin or user_id == owner_id and status != \"cancelled\":"],
         source='''"""Order state changes."""

ALLOWED_NEXT = {"new": {"paid", "cancelled"}, "paid": {"shipped", "cancelled"}, "shipped": {"delivered"}}


def can_transition(status: str, target: str) -> bool:
    return target in ALLOWED_NEXT.get(status, set())


def can_cancel(is_admin: bool, user_id: int, owner_id: int, status: str) -> bool:
    if is_admin or user_id == owner_id and status != "cancelled":
        return True
    return False


def can_view(is_admin: bool, user_id: int, owner_id: int) -> bool:
    return is_admin or user_id == owner_id


def label(status: str) -> str:
    return status.replace("_", " ").title()
''' + HELPERS),
    dict(id="h05", group="arithmetic", path="shop/splits.py", kind=None,
         prompt="split(amount_cents, parts) returns `parts` integers that sum exactly to amount_cents and differ by at most one cent, with the extra cents on the earliest parts.",
         evidence=["base, extra = divmod(amount_cents, parts)", "return [base + 1 if index < extra else base for index in range(parts)]"],
         source='''"""Bill splitting."""


def per_person(amount_cents: int, people: int) -> int:
    if people <= 0:
        raise ValueError("people must be positive")
    return amount_cents // people


def split(amount_cents: int, parts: int) -> list:
    if parts <= 0 or amount_cents < 0:
        raise ValueError("invalid split")
    base, extra = divmod(amount_cents, parts)
    return [base + 1 if index < extra else base for index in range(parts)]


def tip(amount_cents: int, rate: int) -> int:
    return _percent(amount_cents, _clamp(rate, 0, 30))
''' + HELPERS),
    dict(id="h06", group="logic", path="shop/delivery.py", kind=None,
         prompt="send_with_retry calls send() at most 4 times in total (one try plus 3 retries) and stops at the first success, returning whether it succeeded.",
         evidence=["for attempt in range(MAX_RETRIES + 1):", "if send():"],
         source='''"""Webhook delivery."""

MAX_RETRIES = 3
BACKOFF_SECONDS = (1, 2, 4)


def backoff(attempt: int) -> int:
    return BACKOFF_SECONDS[min(attempt, len(BACKOFF_SECONDS) - 1)]


def send_with_retry(send) -> bool:
    for attempt in range(MAX_RETRIES + 1):
        if send():
            return True
    return False


def should_alert(failures: int) -> bool:
    return failures > MAX_RETRIES
''' + HELPERS),
    dict(id="h07", group="logic", path="shop/contacts.py", kind="wrong_action_operation",
         prompt="unique_emails removes duplicate addresses ignoring letter case and keeps the first occurrence of each, in original order and original spelling.",
         evidence=["seen[email.lower()] = email"],
         source='''"""Contact list cleanup."""


def normalize(email: str) -> str:
    return email.strip().lower()


def unique_emails(emails: list) -> list:
    seen = {}
    for email in emails:
        seen[email.lower()] = email
    return list(seen.values())


def domain(email: str) -> str:
    return email.rsplit("@", 1)[-1].lower()


def valid(email: str) -> bool:
    return not _is_blank(email) and email.count("@") == 1
''' + HELPERS),
    dict(id="h08", group="boundary", path="shop/customers.py", kind=None,
         prompt="age_on returns the customer's age in completed years on the given date; the birthday itself counts as completed.",
         evidence=["if (on_month, on_day) < (birth_month, birth_day):", "years -= 1"],
         source='''"""Customer profile rules."""

ADULT_AGE = 18


def age_on(birth_year: int, birth_month: int, birth_day: int, on_year: int, on_month: int, on_day: int) -> int:
    years = on_year - birth_year
    if (on_month, on_day) < (birth_month, birth_day):
        years -= 1
    return years


def is_adult(age: int) -> bool:
    return age >= ADULT_AGE


def initials(name: str) -> str:
    return "".join(part[0].upper() for part in name.split() if part)
''' + HELPERS),
    dict(id="h09", group="logic", path="shop/inventory.py", kind="wrong_execution_flow",
         prompt="reserve(stock, lines) either reserves every line or, if any line exceeds available stock, raises ValueError and leaves stock unchanged.",
         evidence=["stock[sku] -= quantity", 'raise ValueError(f"short on {sku}")'],
         source='''"""Stock reservation."""


def available(stock: dict, sku: str) -> int:
    return stock.get(sku, 0)


def reserve(stock: dict, lines: list) -> None:
    for sku, quantity in lines:
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if available(stock, sku) < quantity:
            raise ValueError(f"short on {sku}")
        stock[sku] -= quantity


def release(stock: dict, lines: list) -> None:
    for sku, quantity in lines:
        stock[sku] = available(stock, sku) + quantity


def low_stock(stock: dict, threshold: int) -> list:
    return sorted(sku for sku, count in stock.items() if count < threshold)
''' + HELPERS),
    dict(id="h10", group="logic", path="shop/carts.py", kind=None,
         prompt="new_cart returns a fresh empty cart each call, so adding to one cart never changes another cart.",
         evidence=['return {"items": [], "coupon": None}'],
         source='''"""Shopping cart helpers."""

DEFAULT_CURRENCY = "VND"


def new_cart() -> dict:
    return {"items": [], "coupon": None}


def add_item(cart: dict, sku: str, quantity: int = 1) -> dict:
    if quantity <= 0:
        raise ValueError("quantity must be positive")
    cart["items"].append((sku, quantity))
    return cart


def item_count(cart: dict) -> int:
    return sum(quantity for _, quantity in cart["items"])
''' + HELPERS),
    dict(id="h11", group="arithmetic", path="shop/tax.py", kind="lacking_domain_knowledge",
         prompt="tax_cents returns 10% VAT on the subtotal after discount, rounded half up to the nearest cent (for example 5 cents of tax on 45 cents).",
         evidence=["return round(taxable * VAT_RATE / 100)"],
         source='''"""Tax calculation."""

VAT_RATE = 10


def taxable_amount(subtotal_cents: int, discount_cents: int) -> int:
    return max(subtotal_cents - discount_cents, 0)


def tax_cents(subtotal_cents: int, discount_cents: int) -> int:
    taxable = taxable_amount(subtotal_cents, discount_cents)
    return round(taxable * VAT_RATE / 100)


def gross(subtotal_cents: int, discount_cents: int) -> int:
    return taxable_amount(subtotal_cents, discount_cents) + tax_cents(subtotal_cents, discount_cents)
''' + HELPERS),
    dict(id="h12", group="arithmetic", path="shop/tickets.py", kind=None,
         prompt="queue(tickets) orders support tickets by priority from highest to lowest, and tickets with equal priority by creation time from oldest to newest.",
         evidence=["return sorted(tickets, key=lambda ticket: (-ticket[0], ticket[1]))"],
         source='''"""Support ticket queue. A ticket is (priority, created_at, title)."""


def queue(tickets: list) -> list:
    return sorted(tickets, key=lambda ticket: (-ticket[0], ticket[1]))


def newest_first(tickets: list) -> list:
    return sorted(tickets, key=lambda ticket: ticket[1], reverse=True)


def urgent(tickets: list, level: int) -> list:
    return [ticket for ticket in tickets if ticket[0] >= level]
''' + HELPERS),
]
