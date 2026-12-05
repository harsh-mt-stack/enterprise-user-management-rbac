# Enterprise User Management & Identity Governance Portal (RBAC)

> **Scope & Attribution:** The React/TypeScript frontend was prototyped using Bolt and integrated to validate end-to-end user journeys and UAT scenarios. The functional requirements, business rules, data contracts, role-based access control (RBAC) matrix, relational database schema, REST API, and automated test suite are my own work.

A full-stack identity and access governance solution designed to model how enterprise applications enforce self-service account workflows alongside strict administrative controls. Built with **Python, FastAPI, and PostgreSQL** to demonstrate requirements-to-implementation traceability—translating business policies, access boundaries, and operational safeguards into enforceable data contracts and automated acceptance tests.

## Live Environment & UAT Demo Access

* **Web Portal (Frontend):** <https://enterprise-user-management-portal.vercel.app>

* **Interactive API Specification (Swagger UI):** <https://enterprise-user-management-api.onrender.com/docs>

* **OpenAPI JSON Contract:** <https://enterprise-user-management-api.onrender.com/openapi.json>

*(Note: Hosted on Render's free tier; the initial request after inactivity may take 30–50 seconds while the container wakes.)*

### UAT Test Personas & Demo Credentials

Use the pre-configured accounts below to verify role boundaries, UI visibility, and API permission enforcement across tiers:

| Persona / Role | Email | Password | Functional Scope | 
| ----- | ----- | ----- | ----- | 
| **Admin** | `admin.demo@example.com` | `AdminDemo123!` | Full directory governance: view all users, edit profiles, assign/revoke roles, activate/deactivate accounts, and delete inactive users | 
| **Support Agent** | `support.demo@example.com` | `SupportDemo123!` | Operational support: view directory, filter by status, and update user profile details; restricted from role changes, deactivation, or deletion | 
| **Standard User** | `user.demo@example.com` | `UserDemo123!` | Self-service only: view and update own profile (`name`, `age`); blocked from viewing directory or administrative endpoints | 

## Role-to-Permission Matrix (RBAC)

Roles (`user`, `support_agent`, `admin`) are decoupled from atomic permissions (`view_own_profile`, `modify_user_roles`, etc.) via a normalized many-to-many relational model and seeded idempotently via `database/migration.py`:

| Permission | `user` (ID 1) | `support_agent` (ID 2) | `admin` (ID 3) | Functional Description | 
| ----- | ----- | ----- | ----- | ----- | 
| `view_own_profile` | Yes | Yes | Yes | Retrieve authenticated user's own record (`GET /users/{id}`) | 
| `update_own_profile` | Yes | Yes | Yes | Modify authenticated user's own `name` and `age` (`PUT /users/{id}`) | 
| `view_all_users_profile` | — | Yes | Yes | Query user directory, filter by active status, and inspect user roles | 
| `update_user_info` | — | Yes | Yes | Update `name` and `age` on another user's account | 
| `deactivate_users` | — | — | Yes | Toggle user account `active` status (`reactivate` / `deactivate`) | 
| `modify_user_roles` | — | — | Yes | Grant or revoke `user`, `support_agent`, or `admin` roles | 
| `delete_users` | — | — | Yes | Permanently delete deactivated user records | 

## Business Rules & Acceptance Criteria Traceability

*(Note: The rules below represent a selected subset of key governance and edge-case constraints implemented in the application, rather than an exhaustive list of all system functionalities and validation behaviors.)*

| Rule ID | Business Rule & Functional Condition | HTTP Status & Error Code | Automated Test Verification | 
| ----- | ----- | ----- | ----- | 
| **BR-01** | **Default Onboarding Role:** Newly registered users receive `active = TRUE` and are automatically assigned the baseline `user` role. | `201 Created` | `test_user_service.py`, `test_integration.py` | 
| **BR-02** | **Unique Identity Constraint:** Duplicate email registration is rejected at the database and service layers. | `409 Conflict` (`EMAIL_ALREADY_EXISTS`) | `test_user_repository.py`, `test_user_service.py`, `test_users.py` | 
| **BR-03** | **Two-Step Deletion Safeguard:** Active accounts cannot be permanently deleted; an admin must first deactivate the user (`active = FALSE`). | `422 Unprocessable Entity` (`ACTIVE_USER_DELETION`) | `test_user_service.py`, `test_users.py`, `test_integration.py` | 
| **BR-04** | **Last Active Admin Deactivation Guard:** The final remaining active `admin` cannot be deactivated, preventing system-wide lockout. | `422 Unprocessable Entity` (`LAST_ADMIN_DEACTIVATION_ERROR`) | `user_service.py` (`modify_user_status`) | 
| **BR-05** | **Last Admin Role Revocation Guard:** The `admin` role cannot be stripped if only one active administrator remains. | `422 Unprocessable Entity` (`LAST_ADMIN_ROLE_DELETION`) | `user_service.py` (`modify_user_role`) | 
| **BR-06** | **Minimum Single-Role Invariant:** A user's sole remaining role cannot be removed (`User must retain at least one role`). | `422 Unprocessable Entity` (`LAST_USER_ROLE_DELETION`) | `user_service.py` (`modify_user_role`) | 
| **BR-07** | **Duplicate Role Assignment Guard:** Assigning a role a user already holds is blocked. | `409 Conflict` (`USER_ROLE_ALREADY_EXISTS`) | `test_user_service.py` | 
| **BR-08** | **Session-to-Account Coupling:** Session validation joins `user_sessions` with `users` (`users.active = TRUE AND deactivated_on IS NULL AND expiry_on > CURRENT_TIMESTAMP`), immediately invalidating sessions if an account is deactivated. | `401 Unauthorized` (`INVALID_SESSION_ERROR`) | `test_user_service.py`, `test_users.py` | 

## Relational Data Model & Validation Contracts

### PostgreSQL Schema (`database/schema.sql`)

```text
users (id PK, name, age CHECK > 0, active DEFAULT TRUE, email UNIQUE, password_hash)
  ├──< user_sessions (id PK, user_id FK -> users ON DELETE CASCADE, session_id UNIQUE, created_on, expiry_on, deactivated_on)
  └──< users_roles (user_id FK, role_id FK, PK(user_id, role_id))
         └──> roles (id PK, name UNIQUE)
                └──< roles_permissions (role_id FK, permission_id FK, PK(role_id, permission_id))
                       └──> permissions (id PK, name UNIQUE)
```

### Input Data Contracts (`app/schemas.py`)

* **Name Validation:** 2–50 Unicode letter characters (`^[\p{L}]+(?:[ '-][\p{L}]+)*$`), supporting international names with spaces, hyphens, or apostrophes.

* **Age Constraint:** Enforced as `> 0` at both the Pydantic contract layer and PostgreSQL `CHECK (age > 0)` constraint.

* **Enumerated Operations:** Status mutations are restricted to `reactivate | deactivate`; role mutations are restricted to roles `admin | support_agent | user` and operations `add | delete`.

## API Endpoint Catalog

All endpoints are prefixed under `/users` and documented interactively at `/docs`:

| Method | Endpoint | Required Permission | Purpose | 
| ----- | ----- | ----- | ----- | 
| `POST` | `/users/` | Public | Register a new user account and assign default `user` role | 
| `POST` | `/users/auth/login` | Public | Verify Argon2 password hash and issue 30-day `HttpOnly` session cookie | 
| `POST` | `/users/auth/logout` | Session Cookie | Revoke active session (`deactivated_on = CURRENT_TIMESTAMP`) and clear cookie | 
| `GET` | `/users/auth/me` | Active Session | Return current authenticated user profile, assigned roles, and effective permissions | 
| `GET` | `/users/` | `view_all_users_profile` | List all users with aggregated roles; supports `?active=true|false` filter | 
| `GET` | `/users/{id}` | `view_own_profile` or `view_all_users_profile` | Retrieve a single user's profile details | 
| `GET` | `/users/{id}/roles` | `view_all_users_profile` | Retrieve all roles assigned to a specific user | 
| `PUT` | `/users/{id}` | `update_own_profile` or `update_user_info` | Update user `name` and `age` | 
| `PATCH` | `/users/change-status` | `deactivate_users` | Reactivate or deactivate a user account (enforces Last Active Admin Guard) | 
| `PATCH` | `/users/admin/modifyuserrole` | `modify_user_roles` | Add or remove a role on a target user account | 
| `DELETE` | `/users/{id}` | `delete_users` | Permanently delete an inactive user record | 

## System Architecture & Repository Structure

The backend enforces a **Controller → Service → Repository** separation of concerns so business rules remain isolated from HTTP transport and SQL queries:

```text
app/
├── main.py                  # FastAPI initialization, CORS policy, global exception registration
├── users.py                 # API routes, request/response contracts, cookie lifecycle
├── user_service.py          # Business logic, RBAC authorization, and governance invariants
├── user_repository.py       # Parameterized PostgreSQL queries (Psycopg 3)
├── user_authentication.py   # Dependency-injected session and permission resolvers
├── schemas.py               # Pydantic validation models and error response contracts
├── database.py              # Transactional connection generator (commit/rollback lifecycle)
├── exceptions.py            # Domain-specific exception definitions
└── exception_handlers.py    # Centralized exception-to-HTTP JSON error mappers

database/
├── schema.sql               # Normalized PostgreSQL DDL with foreign-key cascades
└── migration.py             # Idempotent schema and RBAC permission seeding script

tests/
├── test_users.py            # Route-level HTTP status, auth, and validation contract tests
├── test_user_service.py     # Unit tests isolating business rules and edge-case invariants
├── test_user_repository.py  # Database integration tests verifying SQL queries & constraints
└── test_integration.py      # End-to-end API + PostgreSQL workflow tests

frontend/                    # Bolt-prototyped React / TypeScript client
```

## Technology Stack

| Layer | Technologies | 
| ----- | ----- | 
| **Backend & Validation** | Python 3.12, FastAPI, Uvicorn, Pydantic v2 | 
| **Database & Persistence** | PostgreSQL (Neon Cloud), Psycopg 3 (parameterized SQL) | 
| **Security & Auth** | `pwdlib` (Argon2 password hashing), `secrets` URL-safe tokens, `HttpOnly` cookies | 
| **Quality Assurance** | Pytest (unit, repository, API contract, and end-to-end integration suites) | 
| **API Documentation** | OpenAPI 3.1 / Swagger UI | 
| **Frontend Client** | React, TypeScript, Vite (prototyped via Bolt) | 
| **Cloud Infrastructure** | Vercel (Frontend), Render (Backend API), Neon (Managed PostgreSQL) | 

## Local Verification & Test Execution

### 1. Environment Configuration

```bash
git clone https://github.com/harsh-mt-stack/fastapi_practice.git
cd fastapi_practice
cp .env.example .env
```

Configure `DB_NAME`, `TEST_DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, and `CORS_ORIGINS=http://localhost:5173` in `.env`.

### 2. Initialize Database & Run Backend

```bash
pip install -r requirements.txt
python -m database.migration
fastapi dev app/main.py
```

### 3. Run Automated Acceptance & Integration Tests

```bash
pytest -v
```