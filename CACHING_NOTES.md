# Caching Notes

Cached endpoint: `GET /recipes` (Flask-Caching, SimpleCache, 60s timeout,
`query_string=True` so `?owner=` variants cache separately).

## Reproduced stale-cache bug (before invalidation)

```
1. GET /recipes -> 200 ['First', 'Tomato Soup', 'Pancakes']
2. POST /recipes -> 201 id=4 title='Invalidation Test'
3. GET /recipes -> 200 ['First', 'Tomato Soup', 'Pancakes']  <-- STALE: new recipe missing
   GET /recipes/4 -> 200 title='Invalidation Test' (detail is fresh)
```

The write succeeded in the database, but the cached list kept serving the
pre-write response until the 60s timeout expired. A successful DB write does
not update or expire an in-process cache entry by itself.

## Fix

`cache.clear()` immediately after each successful write in
`recipe_box/recipes/routes.py` (POST /recipes, PUT/PATCH /recipes/<id>,
DELETE /recipes/<id>), never before the write and never on a failed write.

## Verified fresh sequence (after the fix)

```
1. GET /recipes -> 200 ['Invalidation Test', 'First', 'Tomato Soup', 'Pancakes']
2. POST /recipes -> 201 id=5 title='Fresh After Fix'
3. GET /recipes -> 200 ['Fresh After Fix', 'Invalidation Test', 'First', 'Tomato Soup', 'Pancakes']  <-- FRESH: new recipe present
```

Cold vs warm timing measured earlier: cold 0.016089s, warm ~0.0017s (~9x).

## Never cache

- Auth/session and permission checks — a revoked session or removed access
  must take effect immediately; a stale "allowed" is a security hole.
- Account balances, payment status, and checkout inventory — money and stock
  decisions on stale numbers cause double-spends and overselling.
- User-specific data (own profile, settings, `/auth/me`) — it differs per
  user, leaks across users if keyed wrong, and must reflect the user's own
  changes instantly.
- Anything with side effects or that must reflect a just-completed write
  right away — the user reads stale data as "my change didn't save."
