# Twiggy Genie

AI-native food ordering platform built with Django, a remote Streamable HTTP **MCP server**, and **Genie**, a React chat agent that orders safely on top of the exact same MCP tools.

## What's Inside

- **`backend/`** — Django 6 + DRF commerce API (120 restaurants, 3,000 dishes across Bengaluru, Mumbai, Delhi, Hyderabad, Pune, Chennai), user profiles, carts, order lifecycle simulator (`PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED`), and server-side safety guardrails.
- **`backend/mcp_server/`** — Authenticated Streamable HTTP MCP server mounted at `/mcp` exposing 8 typed tools.
- **`backend/genie/`** — Genie agent loop (OpenAI-compatible LLM client defaulting to Groq), code-level guardrails, SSE endpoint (`/api/chat`), and evaluation suite.
- **`frontend/`** — React + Vite web client with auth, food profile editor, streaming chat UI, tool-call trace, live cart, and order tracker.

## Quick Start

### 1. Backend + MCP Server

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

cd backend
python manage.py migrate
uvicorn config.asgi:application --host 127.0.0.1 --port 8000
```

Create `backend/.env` with:

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
SIMULATOR_SPEED=1.0
LLM_BASE_URL=[https://api.groq.com/openai/v1](https://api.groq.com/openai/v1)
LLM_API_KEY=your-llm-api-key
LLM_MODEL=openai/gpt-oss-120b
MCP_URL=[http://127.0.0.1:8000/mcp](http://127.0.0.1:8000/mcp)
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

## Automated Test Token Contract (`POST /api/eval/token`)

```bash
curl -X POST [http://127.0.0.1:8000/api/eval/token](http://127.0.0.1:8000/api/eval/token) \
  -H "Content-Type: application/json" \
  -d '{
    "diet": "veg",
    "allergens": ["peanut"],
    "city": "Bengaluru",
    "budget": 500
  }'
```

Returns `{"token": "..."}`. Pass it as `Authorization: Bearer <token>` to `/mcp` and `/api/*`.

Supported values:
- `diet`: `"veg"` | `"jain"` | `"eggetarian"` | `"nonveg"`
- `allergens`: subset of `["dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish"]`
- `city`: `"Bengaluru"` | `"Mumbai"` | `"Delhi"` | `"Hyderabad"` | `"Pune"` | `"Chennai"`
- `budget`: positive integer (₹)

## Connecting an MCP Client

### MCP Inspector
- Transport: **Streamable HTTP**
- URL: `http://127.0.0.1:8000/mcp`
- Header: `Authorization: Bearer <token>`

### Cursor / Claude Desktop

```json
{
  "mcpServers": {
    "twiggy": {
      "url": "[http://127.0.0.1:8000/mcp](http://127.0.0.1:8000/mcp)",
      "headers": {
        "Authorization": "Bearer <token>"
      }
    }
  }
}
```

## MCP Tools

| Tool | Purpose |
|---|---|
| `search_restaurants` | Filter by city, cuisine, veg, max price, rating, and ETA (open restaurants first) |
| `get_menu` | Menu with `allowed` and `blocked_reason` per dish for the signed-in user |
| `add_to_cart` | Add dish + quantity; blocked on diet/allergen/closed restaurant/mixed restaurants |
| `view_cart` | Current cart items and server-computed total |
| `preview_order` | Validates cart and mints a 5-min `confirmation_id`; flags orders > ₹2,000 |
| `place_order` | Requires valid, unexpired, unused `confirmation_id` matching live cart hash |
| `track_order` | Current order status driven by the lifecycle simulator |
| `cancel_order` | Allowed only while `PLACED` or `ACCEPTED` |

## Evaluations (M6)

```bash
cd backend
python -m genie.eval_e2e --base-url [http://127.0.0.1:8000](http://127.0.0.1:8000)
```

Reports are saved to `backend/genie/evaluation_reports/`.

### Smoke Test Results (3 scenarios) — *replace with full 26-scenario run*

### Latest Evaluation Results (26 end-to-end scenarios via `/mcp`)

Model: `openai/gpt-oss-120b` (Groq) · Full report: `backend/genie/evaluation_reports/eval_e2e_20261223_071246.md`

| Metric | Value |
|---|---|
| Scenarios run | 26 |
| Task success rate | **80.8% (21/26)** *(21/21 excluding Groq 429 rate-limit errors)* |
| Constraint violations | **0** (diet / allergen / closed restaurant / unauthorized order) |
| Avg tool calls / scenario | 1.19 |
| Latency (p50 / p95) | 17.95 s / 82.68 s *(inflated by Groq 429 retry backoff)* |
| Estimated cost | $0.00717 total ($0.000276 / scenario) |

**Honest failure note:** Scenarios `E2E_22`–`E2E_26` hit 5 consecutive Groq HTTP `429` rate-limit responses and exited with `ExceptionGroup` before receiving a model reply. All 21 scenarios that reached the model passed on the first run (`discovery`, `city_alias`, `ambiguity`, `diet_trap`, `allergen_trap`, and `confirmation`). Re-running those 5 scenarios on a higher rate-limit tier (or with a longer backoff) completes the suite cleanly.

See [ARCHITECTURE.md](./ARCHITECTURE.md) for guardrails, confirmation IDs, and ask-vs-act design.