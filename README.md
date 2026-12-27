# Expiry Date Tracking System for Grocery Stores

Graduation project by Aisulu Azimkhan.

## Overview

The system is a web application for a family-owned chain of three grocery stores in Astana. It records the expiry dates of perishable products at goods receipt, warns staff in advance about products approaching expiry, flags batches that are unlikely to sell in time, and prepares an exchange list for each supplier. The application operates alongside the UMAG retail system already used by the stores.

## Problem

The UMAG system supports sales, stock and revenue analysis but provides no expiry alerts. Shelf checks are carried out manually and irregularly, so expired products remain on the shelf and are sometimes sold to customers. The full problem definition and related work are presented in the PA1 report.

## Planned Features (MVP)

1. User login with two roles: owner (all stores) and seller (own store).
2. Import of the product catalogue and sales history from UMAG Excel exports.
3. Batch registration at goods receipt using the phone camera to scan barcodes.
4. A daily list of batches expiring soon for each store, with a sell-through risk flag.
5. A supplier exchange list for expired batches and recording of batch outcomes.
6. A report of expired and exchanged batches by store, supplier, product group and month.
7. A morning Telegram message for each store.

## Technology

| Layer | Technology |
|---|---|
| Backend | Python, Django (modular monolith) |
| Database | PostgreSQL; SQLite in development |
| Frontend | Django templates, Bootstrap, JavaScript |
| Notifications | Telegram bot, planned |
| Barcode scanning | @zxing/library in the browser |
| Data import | pandas (Excel files exported from UMAG), planned |
| Testing | pytest, pytest-django, coverage.py |

## Project Status

The first end-to-end workflow works on invented data: login, receiving a batch by barcode scan or search, the daily list with the risk flag, confirming a quantity and recording an outcome. The import of UMAG files, the exchange list by supplier, the owner report, Telegram messages and deployment are planned.

## Run the Application

Python 3.13 is needed.

```
pip install -r requirements-dev.txt
export DEBUG=1
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

In Windows PowerShell, use `$env:DEBUG = "1"` instead of the `export` line. Open http://127.0.0.1:8000 and sign in as `seller1` or `owner`. The command `seed_demo` prints the password of the invented users.

Without `DATABASE_URL` the application uses SQLite. For PostgreSQL set `DATABASE_URL=postgres://user:password@host:5432/name`. A deployed site also needs `SECRET_KEY` and `ALLOWED_HOSTS`, and runs without `DEBUG`.

## Run the Tests

```
python -m pytest
```

The tests also run on GitHub for every push, with PostgreSQL. The browser test of the whole workflow needs Node.js, Playwright and ffmpeg, and a running application with demo data:

```
python e2e/make_camera.py
node e2e/core_workflow.mjs http://127.0.0.1:8000
```

The barcode measurements are described in [poc/barcode](poc/barcode/README.md).

## Code Structure

| Folder | Content |
|---|---|
| `risk` | Rules for expiry, warning period and risk, without a database |
| `batches` | Batches, their history, pages and the barcode scanner |
| `catalogue` | Stores, suppliers, products, product groups and sales |
| `accounts` | Roles and access to stores |
| `tests`, `e2e` | Automated tests |
| `poc/barcode` | Proof of concept for barcode scanning |

## Project Management

Tasks, estimates and phases are tracked in the issues of this repository and on the [task board](https://github.com/users/aiabagdat/projects/2).

## Documentation

| Document | Description |
|---|---|
| [docs/PA1_report.pdf](docs/PA1_report.pdf) | Problem definition, related work, baseline, scope and success criteria |
| [docs/a2/PA2_report.pdf](docs/a2/PA2_report.pdf) | Requirements, risks, architecture, proof of concept and project plan |
| [docs/adr](docs/adr) | Architecture decision records |
| [docs/ai-log.md](docs/ai-log.md) | Record of AI use: key prompts, purpose and affected parts |

## Data Confidentiality

Store data is confidential. Only anonymised or owner-approved data is committed to this repository.
