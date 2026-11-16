# AI generation prompt — sample change

Update the Python order service so it rejects an order when its total is zero or negative by raising `ValueError` before persisting anything. For a valid order, persist it through `OrderRepository`, mark its status as `created`, and return the saved order. Add tests for invalid and valid totals.

## Acceptance criteria

1. `total <= 0` raises `ValueError`.
2. Rejected orders are not passed to the repository and do not appear in `saved_orders`.
3. `total > 0` is persisted exactly once.
4. A successfully saved order has status `created` and is returned to the caller.
