# LegitAuth — Front-End Mirror + Matching Backend

Complete mirror of `legitauth.site` plus a working FastAPI backend that serves
both the UI and every `/api/*` route the front end calls.

The original site hides its markup behind a base64 + XOR loader. The clone ships
the decoded HTML so it is directly editable; CSS, JavaScript and images are the
original files. `llms.txt` (kept at the repo root) is the canonical client-SDK
contract and the backend follows it.

## Run

```bash
cd legitauth-clone
python -m backend.main            # http://127.0.0.1:8090
```

`HOST` and `PORT` are environment overrides:

```powershell
$env:PORT="8080"; python -m backend.main
```

Requirements: `pip install -r backend/requirements.txt` (FastAPI, Uvicorn,
python-multipart). SQLite ships with Python — no server to install.

`serve.py` still exists for a static-only preview of the UI:

```bash
python serve.py 8090
```

With that server the pages render but every `/api/*` call 404s.

## Seeded accounts

| Role | Login | Password |
| --- | --- | --- |
| Super admin (root) | `rootadmin@legitauth.site` | `Admin@12345` |
| Creator (Enterprise) | `demo@legitauth.site` | `Demo@12345` |
| Creator (Tester/Free) | `tester@legitauth.site` | `Tester@12345` |
| Reseller | `demo_reseller` | `Reseller@12345` |
| Manager | `demo_manager` | `Manager@12345` |

Demo application `DemoApp` (version `1.0`) with user `demouser` / `demopass` and
license `LEGIT-DEMO-1111-2222`. Its Owner ID and secret are generated on first
run and shown in the Apps dashboard.

Seeded promo codes: `LEGITGIFT7` (7-day Enterprise gift) and `LAUNCH20`
(20% off). The admin console signs in through
`POST /api/admin/google-login` with `{"token": "<email>"}`; only whitelisted,
root or staff accounts get through.

OTP codes (signup, password reset, 2FA) are appended to
`backend/outbox/otp.log` and also returned as `dev_otp` in the JSON response so
local testing needs no mail server.

## Pages

| URL | File |
| --- | --- |
| `/` | `index.html` (landing + sign-in) |
| `/login` | `login/index.html` |
| `/home`, `/workspace`, `/apps`, `/analytics`, `/managers`, `/member`, `/resellers`, `/settings`, `/plans`, `/audit-log`, `/discord-bot`, `/pricing`, `/SDK-documentation`, `/dashboard`, `/admin` | `<route>/index.html` |
| `/SDK-documentation/{csharp,cpp,python,js,java,kotlin,rust,go}` | SPA routes |
| `/docs`, `/about`, `/privacy`, `/terms` | static pages |
| `/download/{ahk,auth,bat-converter,cpp,dart,go,java,js,kotlin,php,powershell,python,ruby,rust,swift}` | plain-text SDK files |
| `/app/{slug}` | newest release of that app (404 when unknown) |
| `/llms.txt`, `/robots.txt`, `/sitemap.xml`, `/sw.js` | root files |

Unknown paths fall back to the dashboard shell, so client-side routes resolve.

## Backend layout

```
backend/
  main.py            app wiring, SPA fallback, static mounts, runner
  db.py              SQLite schema, first-run seed, connection helpers
  security.py        PBKDF2 passwords, tokens, CSRF, HWID normalisation
  deps.py            Principal, plan limits, app scoping, role guards
  serializers.py     row -> JSON shapes shared by every dashboard
  messages.py        custom client message catalogue and resolution order
  routers/auth.py    creator/reseller/manager login, signup OTP, 2FA, reset
  routers/creator.py apps, users, licenses, logs, tamper, vault, resellers,
                     managers, tickets, Discord, releases, audit, promos
  routers/admin.py   directories, billing, subscriptions, tickets, promos,
                     security audit, impersonation, whitelist, Discord fleet
  routers/client.py  SDK protocol, update checks, file streaming, /app/{slug}
  routers/public.py  status, notifications, payment submit, AI helper
```

Database file: `backend/legitauth.db` (override with `LEGITAUTH_DB`). Uploads and
releases land in `backend/uploads/`.

## API surface

Client SDK — `llms.txt` is authoritative:

- `POST /api/client/handshake|login|register|session-check|log|tamper-alert`
- `POST /api/client/update/check`, `POST /api/client/stream-file`
- Aliases: `/api/client/auth`, `/api/1.2/login`, `/api/v1/client/*`,
  `/api/v2/auth`, `/api/v1/update/check`

Creator dashboard: `GET /api/creator/profile`, `/apps`, `/analytics-stats`,
`/global-logs`, `/audit-logs`, `/subscription-info`; app-scoped users, licenses,
settings, tamper, custom messages, cloud vault and releases; resellers, managers,
tickets, Discord link keys and scoped reseller bot keys; webhook settings and
promo preview/redeem.

Admin console: analytics, creators/resellers/managers/end-user directories,
payment requests, subscriptions, tickets, broadcasts, database stats, cloud
storage, whitelist + per-admin permissions, global apps, financial summary,
security audit, promo CRUD, Discord fleet, impersonation.

Public: `/api/ping`, `/api/health`, `/api/system-status`, `/api/notifications`,
`/api/payment/submit`, `/api/ai/chat`, `/api/system/restart-discord-bot`.

Auth headers: `Authorization: Bearer <token>` (creator, admin, reseller, manager)
and the SDK's `owner_id` + `secret` + `app_name` + `hwid` JSON body.

Client behaviour encoded from the original: paused app → `503`; kill switch →
`403 [KILL_SWITCH]`; blacklisted HWID → `403`; bad credentials → `400`; banned,
expired or HWID-locked → `403`; too many failures → `429`. Versions `1.0`,
`1.0.0`, `3.x`, `latest` and `auto` always pass; anything else must match the
app version.

Plan limits: free 2 apps / 5 users / 5 licenses, epic 10 / 15 / 15, enterprise
unlimited. Tamper controls need Epic or higher; the cloud protector, reseller
bot keys and Discord bot need Enterprise.

## Assets

- `static/style.css` — one stylesheet shared by every page.
- `static/login.js`, `static/login_modals.js` — landing/sign-in logic.
- `static/app.js`, `static/auth_gate.js`, `static/dashboard_extra.js`,
  `static/dashboard_modals.js` — dashboard shell logic.
- `static/logo.png`, `static/banner.png`, `static/aman.png`, `static/legit.jpg`,
  `static/previews/*`, favicons — original images.
- `cdn-cgi/.../email-decode.min.js` — Cloudflare email decoder.
- `deob/` — deobfuscated copies of the bundles and the extracted API contract
  used while rebuilding the backend.

## External dependencies

Loaded from CDNs exactly like the original: Google Fonts (Inter, JetBrains Mono,
Syne), Font Awesome 6.4/6.5, Google Identity Services, Chart.js, DiceBear
avatars, Discord widgets, Cloudflare insights.

Google sign-in is bound to `legitauth.site`, so the GIS button logs an
origin/client-ID error on `localhost`; the rest of the page is unaffected. The
backend accepts the Google credential token directly, and email-only tokens work
for local testing.

## Notes

- Every HTML response is sent with `Cache-Control: no-store` so edits show after
  a refresh; hashed static assets stay cacheable.
- The mirror keeps the original copy, layout and copy text. Only the API layer is
  new.
