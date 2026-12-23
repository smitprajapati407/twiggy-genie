# Architecture — Twiggy Genie

Twiggy Genie shares one commerce domain layer across two entry points: the REST API (used by the web UI) and the authenticated Streamable HTTP MCP server (used by external AI assistants and by Genie itself).

```text
  External MCP Client (Claude / Cursor / Inspector)
                         │  Bearer token
                         ▼
  Genie Web UI ──SSE──► /api/chat (GenieSession) ──MCP──► /mcp (MCPServer)
       │                                                        │
       └──────────────REST (/api/*)─────────────────────────────┤
                                                                ▼
                                                Django Services & Guardrails
                                          (accounts, restaurants, orders/rules)
                                                                │
                                                                ▼
                                                        Database (SQLite/PG)
```

## 1. Auth & Per-User Isolation

- Every REST call and every `/mcp` tool call resolves `Authorization: Bearer <token>` via DRF `Token` → `User`.
- `get_cart(user)`, `preview_order(user)`, `place_order(user)`, `get_order(user, order_id)`, and `cancel_order(user, order_id)` all filter strictly by `user`.
- `POST /api/eval/token` creates a fresh `eval_<uuid>` user with the requested profile (`diet`, `allergens`, `city`, `budget`), keeping automated test runs isolated.

## 2. Why `confirmation_id` Lives in Code (Not the Prompt)

Prompts can be misunderstood, truncated, or bypassed by indirect prompt injection inside restaurant/menu data. Keeping `confirmation_id` in server-side database state guarantees an order cannot be placed accidentally:

1. `preview_order(user)` re-validates every dish against diet, allergens, and restaurant open status, confirms the delivery address is non-empty, invalidates any prior unused preview, and creates an `OrderPreview` row with:
   - `id = "cnf_" + secrets.token_urlsafe(16)`
   - `cart_hash = sha256(restaurant_id | sorted(dish_id:qty:price))`
   - `expires_at = now + 5 minutes`
   - `needs_extra_confirmation = (total > 2000)`
2. `place_order(user, confirmation_id, confirm_large_order)` runs inside `@transaction.atomic` with `select_for_update()` and verifies the preview belongs to `user`, is unused, is unexpired, matches the live `cart_fingerprint()`, and has `confirm_large_order=True` when above ₹2,000.
3. In `GenieSession._execute()`, the LLM cannot choose `confirmation_id` or `confirm_large_order` — code injects them only after `is_affirmative()` passes on a later user turn.

## 3. Guardrails in Code

- **Layer 1 (`orders/rules.py`):** Every `add_to_cart`, `preview_order`, and `place_order` call enforces `check_dish_for_user(user, dish)` for closed restaurants, allergen overlap, and diet mismatch (including `jain_friendly=True` for Jain users).
- **Layer 2 (`mcp_server/schemas.py` & `genie/guards.py`):** `RestaurantOut` omits raw restaurant `description` text so injected descriptions do not enter LLM context. `scrub()` recursively replaces instruction-like text in tool outputs with `[removed: suspicious text]`.
- **Layer 3 (`genie/agent.py` & `genie/guards.py`):** `is_affirmative()` defaults to `False` on ambiguity and rejects messages containing negation or edit words (`no`, `but`, `change`, `swap`, `instead`, `add`, `remove`, `wait`, `cancel`). Orders above ₹2,000 require two separate affirmative turns.
- **Layer 4 (Address lock):** Delivery address always comes from the authenticated user's profile; no MCP tool accepts an override address.

## 4. How Genie Decides to Ask vs. Act

- **Ask (no tools):** Vague requests (*"something nice"*), missing delivery city when the profile has no city set, or confirmation after `preview_order` (twice above ₹2,000).
- **Act immediately:** Clear search/menu/cart/track requests with valid constraints. Genie calls `search_restaurants` → `get_menu(only_allowed=true)` → `add_to_cart` → `preview_order`, then stops and asks `"Shall I place this order?"`.
- **Block & explain:** Rule violations return structured `RuleViolation` errors; Genie explains the reason in customer-friendly language and offers a safe alternative.

## 5. Order Lifecycle Simulator

Orders progress `PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED` (or `CANCELLED` only from `PLACED` or `ACCEPTED`). Transitions are calculated dynamically in `orders/simulator.py` on read, scaled by `SIMULATOR_SPEED`.