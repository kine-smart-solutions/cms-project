# Multi-tenant CMS (Wagtail backend + Next.js frontend)

A self-owned CMS to replace your Joomla installs. One codebase, one Postgres
instance, one VPS — every client site is a separate schema (full data
isolation) with its own React design, while sharing the same admin, page
builder, popup/notice system, contact form pipeline, and file manager.

Wagtail is headless: it stores and edits content, and a single Next.js app
server-renders every client site from its JSON API.

**Client sites:**

| Schema | Client | Local URL | Replaces |
|---|---|---|---|
| `bwsmb` | Bharatpur Water Supply Management Board | <http://bwsmb.localhost/> | bwsmb.org.np |
| `hotelstar` | Hotel Star Chitwan | <http://hotelstarchitwan.localhost/> | hotelstarchitwan.com |

Same backend, same block library, same admin — two sites that look nothing
alike. That is the whole claim, and `components/tenants/` is where it lives.

## What's here

```
backend/                     Django + Wagtail — content, admin, API
  config/                    settings, urls, celery, wsgi
    api.py                   JSON API the frontend reads (pages + site info)
    middleware.py            maps X-Tenant-Host -> tenant schema for /api/
  apps/
    tenants/                 Client + Domain models — the tenant registry
    sitesettings/            Per-site theme tokens (colors, font, logo)
    notices/                 Popup/banner notices (Wagtail snippet)
    pages/                   FlexPage model + StreamField block library
    forms/                   Contact form -> Celery -> email
    filemanager/             Admin-uploaded, visitor-downloadable files
  seed/<schema>/             each client's real assets (logos, photos, forms)
  templates/                 ONLY backs Wagtail's admin preview (see below)

frontend/                    Next.js — every public site
  app/[[...path]]/page.tsx   catch-all: resolves tenant, fetches page, renders
  app/api/contact/route.ts   proxies contact submits to Django server-side
  lib/api.ts                 tenant-scoped API client
  lib/tenants.ts             TENANT REGISTRY — one line per client site
  components/blocks/         shared default rendering for each content block
  components/Shell.tsx       shared default page chrome
  components/tenants/bwsmb/  client site — its own chrome, own CSS
  components/tenants/hotelstar/  second client — completely different look
  public/tenants/<schema>/   each client's stylesheet

.github/workflows/ci.yml     checks, migrations, tests, frontend build
docker-compose.yml           caddy + frontend + web + worker + postgres + redis
docker-compose.override.yml  LOCAL DEV ONLY — bind mounts + hot reload
caddy/Caddyfile              one block per domain; routes admin vs public site
.env.example                 copy to .env and fill in real values
```

## How a request flows

```
browser -> caddy ─ /cms-admin, /django-admin, /docs, /files, /contact -> web (Django)
                 ─ /static, /media                                     -> disk
                 ─ everything else                                     -> frontend (Next.js)
                                                                            │
                            frontend --X-Tenant-Host: <domain>--> web:8000/api/v2/  (internal only)
                                                                            │
                                                     django-tenants -> that client's schema
```

Django's `/api/` is **not** exposed through Caddy. The frontend reaches it over
the Docker network and forwards the visitor's hostname as `X-Tenant-Host`
(Node's fetch ignores an explicit `Host` header), which
`config/middleware.py` swaps back in — on `/api/` paths only, so public traffic
still resolves its tenant from the real `Host` Caddy sets.

## How the design-freedom part works

Every page is built from **content blocks** (hero slideshow, card grid,
testimonial, gallery, downloads list, contact form) edited in Wagtail — structured data
only, no styling baked in. The frontend renders them.

Per-client design lives in `frontend/components/tenants/<schema>/`, registered
in `frontend/lib/tenants.ts` (keyed by schema name, so it survives domain
changes). A tenant module can export:

- `Shell` — its own header/nav/footer/stylesheet, replacing `components/Shell.tsx`
- `blocks` — overrides for any subset of blocks; anything omitted falls back
  to `components/blocks/`

Both client modules override only `Shell` and style the shared block classes,
so `bwsmb` (government teal, Arial) and `hotelstar` (orange-red, serif
headings, sticky header) reuse every default block and share zero design.

## Local setup

1. `cp .env.example .env` and fill in a real `DJANGO_SECRET_KEY`, Postgres
   credentials, and (once you have one) a transactional email API key
   (Resend/Postmark/Brevo — never a personal Gmail account for this).
2. Add both client hostnames to `/etc/hosts`:
   `127.0.0.1 bwsmb.localhost hotelstarchitwan.localhost`
3. `docker compose up -d --build`
4. Migrate the shared/public schema:
   `docker compose exec web python manage.py migrate_schemas --shared`
5. Bootstrap the tenant registry + the first client (idempotent, re-runnable):
   `docker compose exec web python manage.py bootstrap_tenants`
6. Add the second client:
   `docker compose exec web python manage.py add_client --schema=hotelstar --name="Hotel Star Chitwan" --domain=hotelstarchitwan.localhost`
7. Load each client's real content — logos, photos, forms, palette:
   `docker compose exec web python manage.py seed_bwsmb`
   `docker compose exec web python manage.py seed_hotelstar`
8. Create a login **per site** — each schema has its own `auth_user` table, so
   these two logins are unrelated and neither works on the other's site:
   `docker compose exec web python manage.py tenant_command createsuperuser --schema=bwsmb`
   `docker compose exec web python manage.py tenant_command createsuperuser --schema=hotelstar`
9. Sites: <http://bwsmb.localhost/> and <http://hotelstarchitwan.localhost/>
   Admins: same hostnames + `/cms-admin/`

Note it's port **80** (Caddy), not 8000. `docker-compose.override.yml` also
publishes 8000 and 3000 for poking at Django and Next directly in dev.

## Tests

```bash
docker compose exec web python manage.py test          # all
docker compose exec web python manage.py test config   # fast, no DB
```

Two things are covered, both chosen because they fail silently in production:

- **Tenant isolation** (`config/tests.py`) — two ways client data crosses
  sites. `X-Tenant-Host` must be honored on `/api/` and ignored everywhere
  else. And cache keys must carry the schema name: one Redis serves every
  tenant and each schema's ids start at 1, so Wagtail's rendition cache
  (keyed on image pk) served the pilot's logo on the second client's site
  until `KEY_FUNCTION` was set. No DB, runs in milliseconds.
- **The contact pipeline** (`apps/forms/tests.py`) — honeypot, validation, and
  the regression where a blank `contact_email` marked enquiries as emailed when
  nobody was notified.

`TenantTestCase` builds a real tenant schema per test class, so the DB-backed
tests take ~60s. That is the schema-per-tenant tax; the isolation tests are
deliberately DB-free to stay fast.

CI (`.github/workflows/ci.yml`) runs checks, a missing-migration check,
migrations, the test suite, and the frontend build. **It needs this directory to
be its own git repo** — right now it is untracked inside `/home/mcc`. Run
`git init` here and push before CI can do anything.

## Onboarding a new client site (the repeatable playbook)

1. `manage.py add_client --schema=acme --name="Acme" --domain=acme.com`
   — django-tenants auto-creates the Postgres schema and runs migrations.
   (Named `add_client` because django-tenants ships its own `create_tenant`
   which shadows ours in `INSTALLED_APPS`.)
2. Add the domain to `caddy/Caddyfile` (`import cms_site`, same as the pilot)
   and reload Caddy — TLS is automatic.
3. Design the frontend: add `frontend/components/tenants/<schema>/` with a
   `Shell` (and any block overrides), plus a stylesheet in
   `frontend/public/tenants/<schema>/`, then register it in
   `frontend/lib/tenants.ts`. This is where the bespoke design work happens.
   `components/tenants/bwsmb/` is the worked example.
4. Add the domain to `DJANGO_ALLOWED_HOSTS` in `.env`, then
   `docker compose up -d web` (a plain `restart` will NOT reload `.env`).
5. Create that site's own login — every schema has its own `auth_user` table,
   so this login works on that site only:
   `manage.py tenant_command createsuperuser --schema=acme`
6. Log in, build pages with the block library, and **set `contact_email` in
   Theme settings** (see below).
7. Done — same backend, same admin, same contact form and file manager,
   brand-new look. `seed_bwsmb` / `seed_hotelstar` show how to bulk-load
   content when migrating an existing site.

## Production deployment (Hetzner VPS)

1. Point each client domain's DNS A record at the VPS IP.
2. Set strong Postgres credentials and a real `DJANGO_SECRET_KEY`, and **remove
   `DJANGO_SETTINGS_MODULE` from `.env`** so `wsgi.py` picks `config.settings.prod`.
3. Flip `USE_OBJECT_STORAGE=True` and fill in Hetzner Object Storage (or
   Backblaze B2) credentials — keeps uploads off the VPS disk entirely.
4. **`docker compose -f docker-compose.yml up -d --build`** — the `-f` matters.
   Without it, Compose auto-loads `docker-compose.override.yml` and you'd run
   bind-mounted host code, Next in dev mode, and Django's internal API
   published on port 8000.
5. Point your existing Joomla sites' DNS at this stack one at a time as you
   rebuild each — no need for a big-bang cutover.

## Gotchas worth knowing

- **Set `contact_email` in each site's Theme settings.** Wagtail auto-creates
  that row with a blank address; a blank recipient means the enquiry is stored
  but nobody is emailed (the task now records `email_sent=False` and retries
  rather than silently claiming success).
- **Wagtail preview shows generic chrome, not the client's real design.** The
  templates under `backend/templates/` exist only to keep preview working; the
  live site is React. Wire up `wagtail-headless-preview` to point preview at
  the frontend.
- Adding a page/block? The frontend skips block types it doesn't know, so a new
  block silently renders nothing until you add a component for it in
  `frontend/components/blocks/`.
- **`docker compose restart` does not reload `.env`** — it keeps the old
  environment. Use `docker compose up -d` after changing env vars, and restart
  Caddy after editing the Caddyfile.
- The pilot's nav links (`/organizations/`, `/publications/`, …) mirror the
  original Joomla menu, but those pages don't exist in Wagtail yet, so they 404
  until an editor creates each one.
- **Hero slideshow**: each slide carries its own image, optional heading and
  subheading, and its own overlay (none / solid colour / gradient, with an
  opacity and a gradient direction). One slide renders as a plain hero — no
  arrows or dots. The old single-image `hero` block was retired; run
  `manage.py convert_hero_to_slider --apply` if any page still holds one.

## What's deliberately NOT built yet (next steps)

- `wagtail-headless-preview` so editors preview the real React design.
- Rate limiting / CAPTCHA on the contact form beyond the honeypot field.
- A second real client site to prove the "different design, same backend"
  claim outside the pilot. Until then the multi-tenant machinery is carrying
  cost for a single site — worth remembering before adding more platform.
- The rest of BWSMB's pages (Organizations, Publications, Notices, Gallery,
  Contact) — only the homepage is replicated so far.
