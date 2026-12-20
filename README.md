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
| Notifications | Telegram bot |
| Data import | pandas (Excel files exported from UMAG) |
| Testing | pytest, pytest-django, coverage.py |

## Project Status

Project Assignment 1 (Problem Definition and Related Work) is complete. Implementation has not yet started.

## Project Management

Tasks, estimates and phases are tracked in the issues of this repository and on the [task board](https://github.com/users/aiabagdat/projects/2).

## Documentation

| Document | Description |
|---|---|
| [docs/PA1_report.pdf](docs/PA1_report.pdf) | Problem definition, related work, baseline, scope and success criteria |
| [docs/ai-log.md](docs/ai-log.md) | Record of AI use: key prompts, purpose and affected parts |

## Data Confidentiality

Store data is confidential. Only anonymised or owner-approved data is committed to this repository.
