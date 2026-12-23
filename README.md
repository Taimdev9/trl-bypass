ملف README.md
# TRL Bypass

A modular link-processing platform built with Python 3.12, FastAPI, SQLite,
and vanilla HTML, CSS, and JavaScript. The architecture is designed to scale
to dozens of providers without changes to the core.

The web interface supports English and Arabic with automatic right-to-left
and left-to-right switching.

Important scope note

TRL Bypass does not bypass advertising systems, CAPTCHAs, access keys,
paywalls, or any mechanism designed to restrict access. Providers may only
perform legitimate URL resolution and public content extraction on permitted
hosts. Any provider that would circumvent those mechanisms is out of scope
and will not be added.

---

## Table of Contents

- Features
- Project Structure
- Requirements
- Installation on Termux
- Installation on a Desktop
- Running the Application
- Configuration
- API Reference
- Provider System
- Security
- Testing
- Continuous Integration
- Adding a New Provider
- Roadmap
- License

---

## Features

Backend

- FastAPI application with typed Pydantic models for every request and
  response.
- SQLite persistence using the Python standard library only, with no ORM.
- Modular provider registry with categories and lifecycle statuses.
- In-memory rate limiting per client.
- Request size limit enforced before the body is parsed.
- CORS configured with an explicit allow-list, never a wildcard.
- Admin endpoints disabled by default and unlocked only when an admin token
  is set in the environment.

Endpoints

- GET /api/health - liveness probe with a database check.
- POST /api/bypass/single - process a single URL, anonymous allowed.
- POST /api/bypass/bulk - process up to one hundred URLs, API key required
  with bulk permission.
- GET /api/providers - list every registered provider and its status.
- POST /api/admin/keys - create an API key, admin token required.
- GET /api/admin/keys - list API keys, admin token required.
- DELETE /api/admin/keys/{id} - revoke an API key, admin token required.

Provider System

- Categories: key_systems, ad_link, paste_services, generic.
- Statuses: implemented, planned, unavailable.
- Placeholder providers are visible in the API but never receive traffic.
- A provider is marked implemented only after it passes its tests.

Security

- URL credentials rejected before any outbound call.
- Only http and https schemes are allowed.
- SSRF guard blocks loopback, private, link-local, multicast, and reserved
  addresses before the first request and after every redirect hop.
- API keys stored as SHA-256 hashes at rest. Only a short prefix is stored
  in plaintext for display.
- Admin endpoints return 503 when the admin token is not configured.
- Request size limit of one megabyte by default.

Frontend

- Single mode and bulk mode in a single page.
- Copy-to-clipboard button per result.
- Loading state on the action button while a request is in flight.
- Inline error messages for validation failures.
- Live list of registered providers with status and category.
- Full API reference embedded in the page.
- Responsive layout for mobile screens.
- Bilingual interface with English and Arabic, including full right-to-left
  support. Language preference is remembered in local storage.

---

## Project Structure

```

trl-bypass/

|
|-- .env.example
|-- .gitignore
|-- pytest.ini
|-- README.md
|-- requirements.txt

|
|-- .github/
|   -- workflows/
|       -- ci.yml

|
|-- app/
|   |-- init.py
|   |-- api_keys.py
|   |-- config.py
|   |-- database.py
|   |-- main.py
|   |-- schemas.py
|   |-- security.py

|   |
|   |-- api/
|   |   |-- init.py
|   |   -- routes/
|   |       |-- __init__.py
|   |       |-- admin.py
|   |       |-- bypass.py
|   |       |-- health.py
|   |       -- providers.py

|   |
|   |-- providers/
|   |   |-- init.py
|   |   |-- base.py
|   |   |-- example.py
|   |   |-- generic.py
|   |   |-- placeholders.py
|   |   `-- registry.py

|   |
|   |-- services/
|   |   |-- init.py
|   |   `-- bypass_service.py

|   |
|   -- static/
|       |-- index.html
|       |-- css/
|       |   -- style.css
|       -- js/
|           |-- app.js
|           -- i18n.js

|
-- tests/
    |-- __init__.py
    |-- conftest.py
    |-- test_api_keys.py
    |-- test_bypass.py
    |-- test_database.py
    |-- test_health.py
    |-- test_providers.py
    -- test_security.py

```

---

## Requirements

- Python 3.12 or newer.
- pip for installing dependencies.
- SQLite is bundled with Python and does not need a separate installation.

The following packages are installed from requirements.txt:

- fastapi
- uvicorn with the standard extras
- pydantic
- pydantic-settings
- httpx
- pytest
- pytest-asyncio

---

## Installation on Termux

Termux is the primary target environment for mobile deployment.

Step one, update Termux packages.

```

pkg update && pkg upgrade -y

```

Step two, install Python.

```

pkg install python -y

```

Step three, move into the project directory.

```

cd trl-bypass

```

Step four, upgrade pip and install dependencies.

```

pip install --upgrade pip
pip install -r requirements.txt

```

Step five, optionally prepare the environment file.

```

cp .env.example .env

```

Then open .env and set TRL_ADMIN_TOKEN to a random secret if you need to
use the admin endpoints. Leave the file untouched if you do not.

---

## Installation on a Desktop

Linux and macOS are identical to the Termux steps except the package
manager.

```

python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

```

On Windows, activate the virtual environment with:

```

.venv\Scripts\activate

```

---

## Running the Application

Start the development server with auto-reload.

```

uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

```

Open the browser at:

```

http://127.0.0.1:8000/

```

The interactive OpenAPI documentation is available at:

```

http://127.0.0.1:8000/docs

```

To listen on all network interfaces instead of only localhost, replace
127.0.0.1 with 0.0.0.0. Only do this on a trusted network or behind a
reverse proxy.

---

## Configuration

All settings are read from environment variables with the TRL_ prefix.
Copy .env.example to .env and adjust as needed.

General

- TRL_DEBUG - enables debug mode. Default: false.
- TRL_HOST - host binding for the server. Default: 127.0.0.1.
- TRL_PORT - port binding for the server. Default: 8000.
- TRL_DATABASE_PATH - path to the SQLite database file. Default: data/trl.db.
- TRL_CORS_ORIGINS - JSON array of allowed origins. Defaults to localhost
  on port 8000.

Request limits

- TRL_MAX_BULK_ITEMS - maximum number of URLs in a bulk request. Default: 100.
- TRL_MAX_URL_LENGTH - maximum URL length in characters. Default: 2048.
- TRL_MAX_REQUEST_SIZE_BYTES - maximum request body size in bytes.
  Default: 1048576.

Rate limiting

- TRL_RATE_LIMIT_PER_MINUTE - single-mode rate limit per client.
  Default: 60.
- TRL_BULK_RATE_LIMIT_PER_MINUTE - bulk-mode rate limit per key.
  Default: 10.

Admin

- TRL_ADMIN_TOKEN - bearer token required for admin endpoints. Leave empty
  to disable admin endpoints completely. Never commit a real token to
  version control.

Provider HTTP behaviour

- TRL_PROVIDER_HTTP_TIMEOUT - timeout in seconds for outbound provider
  requests. Default: 10.0.
- TRL_PROVIDER_HTTP_MAX_REDIRECTS - maximum number of redirects to follow.
  Default: 5.

---

## API Reference

Health

```

GET /api/health

```

Response:

```

{
"status": "ok",
"app": "TRL Bypass",
"version": "0.3.0",
"database": "ok"
}

```

Single bypass

```

POST /api/bypass/single
Content-Type: application/json

{
"url": "https://example.com/path"
}

```

Response:

```

{
"success": true,
"url": "https://example.com/path",
"provider": "passthrough",
"message": "Passthrough - URL returned unchanged.",
"final_url": "https://example.com/path"
}

```

Anonymous callers are allowed but rate-limited. To attribute the request to
an API key instead of an IP address, send:

```

Authorization: Bearer trl_...

```

Bulk bypass

```

POST /api/bypass/bulk
Content-Type: application/json
Authorization: Bearer trl_...

{
"urls": [
"https://example.com/a",
"https://example.org/b"
]
}

```

Response: an array of objects with the same shape as the single response.

Requires an API key with bulk permission. Default bulk rate limit is ten
requests per minute per key.

Providers

```

GET /api/providers

```

Response: an array of provider objects. Example:

```

[
{
"name": "passthrough",
"category": "generic",
"status": "implemented",
"description": "Returns example.com and example.org URLs unchanged.",
"supported_hosts": ["example.com", "example.org"]
},
{
"name": "generic_http",
"category": "generic",
"status": "implemented",
"description": "Follows HTTP redirects for public http and https URLs.",
"supported_hosts": []
},
{
"name": "placeholder_key_system",
"category": "key_systems",
"status": "planned",
"description": "Planned key-system provider, not implemented.",
"supported_hosts": ["placeholder-keys.example"]
}
]

```

Admin - create API key

```

POST /api/admin/keys
Content-Type: application/json
Authorization: Bearer <TRL_ADMIN_TOKEN>

{
"user_id": "alice",
"label": "primary",
"can_bulk": true
}

```

Response:

```

{
"id": 1,
"raw_key": "trl_...",
"key_prefix": "trl_abcd1234",
"user_id": "alice",
"label": "primary",
"can_bulk": true
}

```

The raw key is shown once. It is stored as a SHA-256 hash and cannot be
recovered later. Save it immediately.

Admin - list API keys

```

GET /api/admin/keys
Authorization: Bearer <TRL_ADMIN_TOKEN>

```

Returns every key, including prefix, owner, label, active flag, bulk
permission flag, creation time, and last-used time.

Admin - revoke API key

```

DELETE /api/admin/keys/{id}
Authorization: Bearer <TRL_ADMIN_TOKEN>

```

Sets the key to inactive. It will no longer authenticate.

---

## Provider System

The provider system is the extension point of the platform. Every provider
is an independent module that subclasses BaseProvider, declares its
supported hosts, and implements a single async method.

Provider properties

- name - unique identifier.
- category - one of key_systems, ad_link, paste_services, generic.
- status - one of implemented, planned, unavailable.
- description - human-readable explanation shown in the API and UI.
- supported_hosts - list of hostnames the provider matches.
- is_fallback - when true, the provider handles any URL that no specific
  provider matched, subject to security checks.

Dispatch order

When a URL is submitted to the bypass service, it is routed in this order.

1. Shape validation. Scheme, host, and credentials are checked.
2. Specific provider. The registry is scanned for the first implemented,
   non-fallback provider whose can_handle returns true.
3. Planned provider. If no implemented provider matches but a planned one
   does, the URL is rejected with a message that the service is planned.
4. Fallback provider. If a fallback provider is registered and the URL is
   safe, it is used.
5. No provider. The URL is rejected with a clear message.

Only providers with status implemented are ever invoked. Planned providers
are visible in the API and UI so the roadmap is transparent, but they
receive no traffic.

---

## Security

URL validation

- Only http and https schemes are accepted.
- URLs containing a username or password are rejected.
- A URL without a host is rejected.
- URLs longer than TRL_MAX_URL_LENGTH are rejected.

SSRF protection

Before any outbound request, the hostname is resolved and every resulting
IP address is checked. Addresses in the loopback, private, link-local,
multicast, and reserved ranges are rejected. The same check runs again on
every redirect hop, so a provider cannot be tricked into following a
redirect to an internal address.

Rate limiting

Single mode limits requests per IP address or per API key. Bulk mode limits
requests per API key. The default limits are configurable through
environment variables. Rate limit state is held in memory and is per
process. Restarting the server clears the counters.

Request size limit

Any request whose declared Content-Length exceeds
TRL_MAX_REQUEST_SIZE_BYTES is rejected with HTTP 413 before the body is
parsed.

API keys

API keys are generated with the trl_ prefix followed by a long random
token. Only a SHA-256 hash is stored in the database. The first twelve
characters of the raw key are stored as a display prefix so an
administrator can identify keys without seeing them again.

Admin endpoints

Admin endpoints require the TRL_ADMIN_TOKEN environment variable. If it is
not set, every admin request returns HTTP 503. If it is set, requests must
include a matching Authorization header. There is no default token and no
fallback value.

CORS

Cross-origin requests are allowed only from origins listed in
TRL_CORS_ORIGINS. No wildcard is used. Credentials are not allowed.

Secrets

No secrets are ever stored in code. Every configurable value comes from an
environment variable. The .env file is ignored by version control.

---

## Testing

Run the full test suite with:

```

pytest -v

```

The suite covers:

- test_health.py - liveness endpoint shape and database check.
- test_bypass.py - single and bulk flows, invalid schemes, credential
  rejection, planned provider handling, missing URL validation, missing
  API key, missing bulk permission.
- test_providers.py - registry composition, category coverage, planned
  provider detection, generic redirect following with mocked DNS and HTTP.
- test_database.py - request persistence and table creation.
- test_api_keys.py - key hashing, validation, revocation, admin endpoint
  gating.
- test_security.py - URL validation, private IP blocking, rate limiting,
  request size limit.

Tests are designed to run fully offline. Outbound HTTP calls are mocked so
the suite produces consistent results in any environment, including
continuous integration containers without internet access.

---

## Continuous Integration

A GitHub Actions workflow runs the test suite on every push and pull
request to the main branches. The workflow is defined in
.github/workflows/ci.yml and executes on Python 3.12. It installs the
dependencies from requirements.txt and runs pytest with verbose output.

---

## Adding a New Provider

To add support for a new service, create a new file under app/providers/
named after the service. Subclass BaseProvider, set the name, category,
status, description, and supported hosts, and implement the bypass method.

Example skeleton:

```

from .base import (
BaseProvider,
BypassResult,
ProviderCategory,
ProviderStatus,
)

class MyServiceProvider(BaseProvider):
name = "my_service"
category = ProviderCategory.PASTE_SERVICES
status = ProviderStatus.PLANNED
description = "Resolves public pastes from my-service.example."
supported_hosts = ["my-service.example"]

```

Then register it in app/providers/registry.py so the application can
discover it.

Rules for providers

- Never bypass advertising systems, CAPTCHAs, access keys, paywalls, or
  subscription gates.
- Never bypass authentication or authorization.
- Never perform actions that violate the terms of service of the target
  service.
- Validate the target URL with is_safe_external_url before any outbound
  request, including inside redirect loops.
- Keep the provider stateless. Do not store per-user data.
- Mark a provider as IMPLEMENTED only after it passes its own tests in
  tests/test_providers.py or in a dedicated test file.
- Until then, use PLANNED so it is visible in the API but receives no
  traffic.

---

## Roadmap

Current release

- Core backend, database layer, and provider registry.
- API key system with hashing and bulk permission.
- Security layer covering URL validation, SSRF protection, rate limiting,
  request size limits, and strict CORS.
- Bilingual frontend with right-to-left support.
- Test suite and continuous integration.

Upcoming

- Real providers for services that allow legitimate URL resolution.
- A history page in the frontend to browse past requests.
- A shared rate limit store for multi-process deployments.
- Pagination for the admin API key list.
- A GET fallback for the generic provider when HEAD is not supported.

Explicitly out of scope

- Bypassing advertising systems.
- Bypassing CAPTCHAs.
- Bypassing access keys or subscription gates.
- Any action that violates the terms of service of the target service.

---

## License

No license has been chosen yet. The project is currently intended for
private use. A license will be added before any public distribution.
```

