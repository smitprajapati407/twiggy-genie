
## Live Demo

- **Web App :** https://twiggy-genie-bice-two.vercel.app


  # Twiggy Genie

AI-native food ordering platform built with Django, a remote Streamable HTTP **MCP server**, and **Genie**, a React chat agent that orders safely on top of the exact same MCP tools.

## Live Demo

- **Web App (Frontend):** [https://twiggy-genie-bice-two.vercel.app](https://twiggy-genie-bice-two.vercel.app)
- **Backend API:** [https://twiggy-genie-production-51b33808.up.railway.app](https://twiggy-genie-production-51b33808.up.railway.app)
- **MCP Server Endpoint:** [https://twiggy-genie-production-51b33808.up.railway.app/mcp](https://twiggy-genie-production-51b33808.up.railway.app/mcp)

## What's Inside

- **`backend/`** — Django 6 + DRF commerce API (120 restaurants, 3,000 dishes across Bengaluru, Mumbai, Delhi, Hyderabad, Pune, Chennai), user profiles, carts, order lifecycle simulator (`PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED`), and server-side safety guardrails.
- **`backend/mcp_server/`** — Authenticated Streamable HTTP MCP server mounted at `/mcp` exposing **11 typed tools** (8 required + 3 cart-edit tools for smooth multi-turn swaps).
- **`backend/genie/`** — Genie agent loop (OpenAI-compatible LLM client with automatic Groq multi-model fallback), code-level guardrails, SSE chat (`/api/chat`), natural Indian female TTS (`/api/tts`), and end-to-end eval suite (`eval_e2e.py`).
- **`frontend/`** — Bright, modern React + Vite food-app UI with 2-step signup, per-city locality picker, 1-click demo account, voice input/output, Hinglish support, Explore browsing, live cart, and labeled vertical order tracker.

## Quick Start

### 1. Backend + MCP Server

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

cd backend
python manage.py migrate
python manage.py seed_data
uvicorn config.asgi:application --host 127.0.0.1 --port 8000
```

Copy `backend/.env.example` to `backend/.env` and fill in your values:

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
SIMULATOR_SPEED=1.0
DATABASE_URL=
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_API_KEY=your-llm-api-key
LLM_MODEL=openai/gpt-oss-20b
LLM_FALLBACK_MODELS=openai/gpt-oss-20b,qwen/qwen3.8-27b,openai/gpt-oss-120b
MCP_URL=http://127.0.0.1:8000/mcp
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Click **Try instant demo (Veg · No peanuts · Bengaluru)** to test immediately without creating an account.

## Test Logins

No hardcoded passwords are stored in the repository. Judges can access the app in 3 ways:

1. **1-Click Demo Account:** Click **Try instant demo (Veg · No peanuts · Bengaluru)** on the login screen.
2. **Automated Eval Token:** Call `POST /api/eval/token` with `{diet, allergens, city, budget}` to generate a fresh test user and bearer token.
3. **Custom Signup:** Use the 2-step onboarding flow to create a profile with custom diet, allergens, locality, and budget.

## Automated Test Token Contract (`POST /api/eval/token`)

```bash
curl -X POST http://127.0.0.1:8000/api/eval/token \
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
- URL: `[https://twiggy-genie-production-51b33808.up.railway.app/mcp](https://twiggy-genie-production-51b33808.up.railway.app/mcp)` *(or `[http://127.0.0.1:8000/mcp](http://127.0.0.1:8000/mcp)` locally)*
- Header: `Authorization: Bearer <token>`

### Cursor / Claude Desktop

```json
{
  "mcpServers": {
    "twiggy": {
      "url": "https://twiggy-genie-production-51b33808.up.railway.app/mcp",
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
| `update_cart_item` | Set exact quantity for a cart item (`0` removes it) — powers multi-turn edits |
| `remove_from_cart` | Remove a dish cleanly for swaps |
| `clear_cart` | Empty the cart before switching restaurants |
| `view_cart` | Current cart items and server-computed total |
| `preview_order` | Validates cart and mints a 5-min `confirmation_id`; flags orders > ₹2,000 |
| `place_order` | Requires valid, unexpired, unused `confirmation_id` matching live cart hash |
| `track_order` | Current order status driven by the lifecycle simulator |
| `cancel_order` | Allowed only while `PLACED` or `ACCEPTED` |

## Feature Status

| Area | Status | Notes |
| --- | --- | --- |
| M1: Auth & Profile (diet, allergens, city, budget, address) | ✅ Complete | Custom user model, bearer tokens, 2-step onboarding |
| M2: Commerce API, ETA, closed-restaurant rules & lifecycle simulator | ✅ Complete | 120 restaurants, 3,000 dishes, `PLACED → DELIVERED` |
| M3: Streamable HTTP MCP server (`/mcp`) & confirmation ID flow | ✅ Complete | 11 tools (8 required + 3 cart-edit), bearer auth |
| M4: Genie multi-turn agent, clarifying questions & preview card | ✅ Complete | SSE streaming, shared cart with Explore mode |
| M5: Code-level guardrails (allergens, diet, >₹2,000 double confirm) | ✅ Complete | Enforced in backend services, not prompt-only |
| M6: End-to-end evals (≥25 scenarios) | ✅ Complete | 26 scenarios; 21/26 (21/21 ex-429), 0 violations |
| Bonus: Voice (speech in/out), Hinglish, Explore mode, LLM fallback | ✅ Complete | Web Speech API + `edge-tts` (`en-IN-NeerjaExpressiveNeural`) |

## Bonus Features

- **Voice Ordering (Speech In & Out):**
  - **Speech In:** Browser Web Speech API mic button (`en-IN`) handling English and Hinglish commands.
  - **Speech Out:** Server-side `POST /api/tts` endpoint powered by `edge-tts` (`en-IN-NeerjaExpressiveNeural`) streaming a natural Indian female voice in memory (no API key or static MP3 files needed).
- **Hinglish Support:** Understands and replies naturally in Hinglish, including Hinglish confirmation/rejection guardrails (`"haan kar do"`, `"theek hai"`, `"bhej do"`, `"mat karo"`, `"rehne do"`).
- **Rate-Limit Resilience:** Automatic multi-model Groq fallback on HTTP `429` plus retries on malformed `400` tool-call JSON so demos stay responsive.
- **2-Step Onboarding & Locality Picker:** Progress-tracked signup with diet cards, per-city quick-pick localities, `"No allergies"` toggle, budget presets, and 1-click demo access.

## Evaluations

```bash
cd backend
python -m genie.eval_e2e --base-url http://127.0.0.1:8000
```

Reports are saved to `backend/genie/evaluation_reports/`.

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

**Failure note:** Scenarios `E2E_22`–`E2E_26` hit 5 consecutive Groq HTTP `429` rate-limit responses and exited with `ExceptionGroup` before receiving a model reply. All 21 scenarios that reached the model passed on the first run (`discovery`, `city_alias`, `ambiguity`, `diet_trap`, `allergen_trap`, and `confirmation`). Multi-model fallback (`LLM_FALLBACK_MODELS`) was added afterward to prevent `429` failures during live demos.

See [ARCHITECTURE.md](./ARCHITECTURE.md) for guardrails, confirmation IDs, and ask-vs-act design.

## API Overview

- `GET /api/health` — liveness check
- `POST /api/auth/signup` / `POST /api/auth/login` — user authentication
- `GET|PATCH /api/me` — profile, diet, allergens, address, city, budget
- `POST /api/eval/token` — automated test user + token generator
- `GET /api/restaurants` / `GET /api/restaurants/<id>/menu` — catalog & ETA search
- `GET|DELETE /api/cart` / `POST /api/cart/items` — cart management
- `POST /api/orders/preview` / `GET|POST /api/orders` / `GET /api/orders/<id>` / `POST /api/orders/<id>/cancel` — orders & tracking
- `POST /api/chat` — Genie SSE chat endpoint
- `POST /api/tts` — natural Indian female MP3 text-to-speech (`edge-tts`)

## AI Usage Log

- **Development & Review:** Used AI coding assistance for debugging deployment configuration, fixing edge cases (`edge-tts` versioning, Groq `429`/`400` fallback logic, `VITE_API_URL` wiring), structuring `README.md` and `ARCHITECTURE.md`, and designing the 26-scenario E2E eval suite.
- **Verification:** All changes were verified locally and against the live Railway/Vercel deployment (`manage.py check`, `npm run build`, live `/api/eval/token`, live `/mcp`, and live Genie chat/voice flows).
