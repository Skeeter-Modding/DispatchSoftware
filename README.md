# Dispatch System

A comprehensive AI-powered dispatch management system for dump truck and aggregate hauling operations.

**Created by:** [Skeeter-Modding](https://github.com/Skeeter-Modding)

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-Proprietary-red.svg)

---

## Features

### Core Dispatch Operations
- **Driver Management** - Track drivers, contact info, home locations
- **Fleet Management** - Trucks with capacity, type, and GPS device linking
- **Daily Assignments** - Link drivers to trucks for daily operations
- **Job Management** - Manage construction sites and delivery locations
- **Order Management** - Create orders with tonnage tracking and fulfillment status
- **Load Dispatch** - Create and track individual loads with real-time status

### AI-Powered Intelligence
- **AI Dispatch Optimization** - Smart truck-to-order matching based on:
  - Productivity calculations (tons/day per route)
  - Deadhead distance minimization
  - Workload balancing across drivers
  - Truck type suitability for materials
- **AI Assistant** - Conversational assistant powered by Groq (Llama 3.3 70B)
  - Ask questions about operations in natural language
  - Get real-time status updates
  - Query drivers, loads, orders, and trucks
- **Automatic Tonnage Splitting** - Large orders automatically split across multiple trucks

### Real-Time Tracking
- **Samsara GPS Integration** - Automatic location updates from GPS devices
- **Geofence Detection** - Auto-update load status based on location
- **Status Workflow**: `Assigned → En Route → At Job → Delivering → Complete`
- **Live Dashboard** - Real-time overview with auto-refresh

### Order Fulfillment
- **Tonnage Tracking** - Track tons ordered vs. delivered
- **Partial Load Handling** - Support for multi-day order fulfillment
- **Priority Management** - Urgent, high, normal, low priority levels

---

## Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/Skeeter-Modding/DispatchSoftware.git
   cd DispatchSoftware
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables** (auth is required; AI is optional)

   The app fails closed: until `DISPATCH_ADMIN_PASSWORD` and
   `SECRET_KEY` are set, every protected route is denied. There is no
   default password.
   ```bash
   export DISPATCH_ADMIN_USERNAME=admin
   export DISPATCH_ADMIN_PASSWORD='choose-a-long-random-password'
   export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
   export GROQ_API_KEY=your_groq_api_key
   export SECRET_KEY=your_secret_key
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the system**
   Open browser to: `http://localhost:5500`

### Deploy to Render

1. Connect your GitHub repository to [Render](https://render.com)
2. Create a new Web Service
3. Set environment variables:
   - `DISPATCH_ADMIN_PASSWORD` - **Required.** Operator login password (no default)
   - `SECRET_KEY` - **Required.** A secure random string for sessions
   - `DISPATCH_ADMIN_USERNAME` - Optional login username (default `admin`)
   - `SESSION_COOKIE_SECURE` - `true` on Render/HTTPS (set in render.yaml)
   - `GROQ_API_KEY` - Your Groq API key for AI features
4. Deploy, then log in at `/login`

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Flask 3.0 (Python 3.11+) |
| Database | SQLite |
| AI/LLM | Groq API (Llama 3.3 70B) |
| Frontend | Bootstrap 5, Vanilla JS |
| Icons | Font Awesome 6 |
| Deployment | Render, Gunicorn |

---

## Security Features

- **Authentication (fail closed)** - Every route except `/healthz`,
  `/login`, and static assets requires a logged-in session
  (`DISPATCH_ADMIN_USERNAME` / `DISPATCH_ADMIN_PASSWORD`). No default
  password and no fallback `SECRET_KEY`: if either env var is unset,
  protected routes are denied.
- **CSRF Protection** - Mutating requests require a per-session CSRF
  token (`X-CSRF-Token` header for fetch calls, `csrf_token` form
  field for forms); session cookie is HttpOnly + SameSite=Lax.
- **No PII in source control** - Databases (`*.db`) and the private
  seed file (`seed_data.local.json`) are git-ignored and must never be
  committed. Driver roster/parking/fleet data is loaded from that
  private seed file (see `seed_data.example.json`), not hardcoded.

- **Rate Limiting** - 100 requests/minute per IP on AI endpoints
- **Prompt Injection Protection** - Input sanitization and hardened system prompts
- **XSS Prevention** - Output sanitization and Content Security Policy
- **Security Headers** - X-Frame-Options, X-Content-Type-Options, etc.
- **SQL Injection Protection** - Parameterized queries throughout
- **Input Validation** - Whitelist validation on status updates

---

## Project Structure

```
DispatchSoftware/
├── app.py                    # Main Flask application
├── ai_knowledge.py           # AI dispatch engine and scoring
├── requirements.txt          # Python dependencies
├── database/
│   └── schema.sql           # Database schema (DB files are git-ignored)
└── templates/
    ├── base.html            # Base template
    ├── dashboard.html       # Main dashboard
    ├── dispatch.html        # Dispatch interface
    ├── orders.html          # Order management
    ├── loads.html           # Load tracking
    ├── ai_assistant.html    # AI chat interface
    ├── drivers.html         # Driver management
    ├── trucks.html          # Fleet management
    └── samsara.html          # GPS integration
```

---

## API Endpoints

### AI Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ai/optimize` | POST | Get AI dispatch recommendations |
| `/api/ai/chat` | POST | Chat with AI assistant |
| `/api/ai/apply-recommendation` | POST | Apply an AI recommendation |

### Load Management
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/loads/<id>/status` | POST | Update load status |
| `/api/loads/create` | POST | Create new load |

### Orders
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/orders` | GET/POST | List/create orders |
| `/api/orders/<id>` | DELETE | Delete order |

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DISPATCH_ADMIN_PASSWORD` | **Yes** | Operator login password; no default, app denies protected routes until set |
| `SECRET_KEY` | **Yes** | Flask session secret key; no fallback |
| `DISPATCH_ADMIN_USERNAME` | No | Login username (default `admin`) |
| `SESSION_COOKIE_SECURE` | On HTTPS | Set `true` when served over HTTPS |
| `DISPATCH_SEED_FILE` | No | Private seed JSON path (default `seed_data.local.json`, git-ignored) |
| `GROQ_API_KEY` | For AI | Groq API key for AI assistant |

---

## Usage

### Daily Workflow

1. **Morning Setup**
   - Go to Dispatch → Create driver assignments
   - Link drivers to trucks for the day

2. **Create Orders**
   - Orders → New Order
   - Set customer, material, tonnage, priority

3. **AI Optimization**
   - Click "AI Optimize" on Orders page
   - Review recommendations (shows truck assignments, tons/day capacity)
   - Click "Apply" or "Apply All" to create loads

4. **Monitor Operations**
   - Dashboard for overview
   - Loads page for detailed tracking
   - AI Assistant for questions

### AI Assistant Examples

Ask the AI assistant questions like:
- "What's the status today?"
- "Who's driving today?"
- "How many pending orders do we have?"
- "Tell me about loads going to Brunswick"

---

## Contributing

This is a proprietary system for private internal use.

---

## License

Proprietary - Private Internal Use

---

## Author

**Created by [Skeeter-Modding](https://github.com/Skeeter-Modding)**

For support, open an issue on GitHub.
