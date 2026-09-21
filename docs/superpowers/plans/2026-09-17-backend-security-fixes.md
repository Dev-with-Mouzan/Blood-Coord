# Backend Security Fixes Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix all medium and low severity backend issues in D:\Blood-Coord\backend.

**Architecture:** Apply targeted fixes to existing files without restructuring. Changes include security headers, CORS validation, JWT expiry, datetime fixes, exception handling, phone verification, SQLAlchemy query style, and environment variable documentation.

**Tech Stack:** Python, FastAPI, SQLAlchemy, JWT (python-jose), pydantic.

**Spec:** User-provided list of fixes.

## Global Constraints

- Maintain existing code style and conventions.
- No new dependencies.
- Ensure Python syntax compiles after each change.

---

### Task 1: Add security headers middleware and fix CORS configuration

**Files:**
- Modify: `app/main.py:50-65`

**Interfaces:**
- Consumes: `settings.CORS_ORIGINS`
- Produces: Modified FastAPI app with middleware.

- [ ] **Step 1: Read the current main.py file**
- [ ] **Step 2: Add security headers middleware class**
- [ ] **Step 3: Add CORS validation logic**
- [ ] **Step 4: Verify syntax compiles**

```bash
python -m py_compile app/main.py
```

- [ ] **Step 5: Commit**

```bash
git add app/main.py
git commit -m "fix: add security headers and CORS validation"
```

### Task 2: Improve JWT token expiry

**Files:**
- Modify: `app/core/security.py:21-27`

**Interfaces:**
- Consumes: `settings.ACCESS_TOKEN_EXPIRE_MINUTES`
- Produces: Modified `create_access_token` function.

- [ ] **Step 1: Read current security.py**
- [ ] **Step 2: Change token expiry from 24h to 2h**
- [ ] **Step 3: Add comment about refresh tokens**
- [ ] **Step 4: Verify syntax compiles**

```bash
python -m py_compile app/core/security.py
```

- [ ] **Step 5: Commit**

```bash
git add app/core/security.py
git commit -m "fix: reduce JWT expiry to 2h, add refresh token note"
```

### Task 3: Fix datetime.utcnow in notification model

**Files:**
- Modify: `app/models/notification.py:1,20`

**Interfaces:**
- Consumes: `datetime` module
- Produces: Updated `created_at` column default.

- [ ] **Step 1: Read current notification.py**
- [ ] **Step 2: Import timezone from datetime**
- [ ] **Step 3: Replace datetime.utcnow with datetime.now(timezone.utc)**
- [ ] **Step 4: Verify syntax compiles**

```bash
python -m py_compile app/models/notification.py
```

- [ ] **Step 5: Commit**

```bash
git add app/models/notification.py
git commit -m "fix: replace datetime.utcnow with timezone-aware utcnow"
```

### Task 4: Fix notification error swallowing in chat endpoint

**Files:**
- Modify: `app/api/v1/endpoints/chat.py:184-187`

**Interfaces:**
- Consumes: Exception handling
- Produces: Logged warning.

- [ ] **Step 1: Read current chat.py**
- [ ] **Step 2: Add logging import**
- [ ] **Step 3: Replace bare except with logging.warning**
- [ ] **Step 4: Verify syntax compiles**

```bash
python -m py_compile app/api/v1/endpoints/chat.py
```

- [ ] **Step 5: Commit**

```bash
git add app/api/v1/endpoints/chat.py
git commit -m "fix: log notification creation errors instead of swallowing"
```

### Task 5: Add phone_verified check in dependencies

**Files:**
- Modify: `app/dependencies.py:42-63`

**Interfaces:**
- Consumes: `Donor.phone_verified`, `Requester.phone_verified`
- Produces: 403 HTTP exceptions.

- [ ] **Step 1: Read current dependencies.py**
- [ ] **Step 2: Add phone_verified check in get_current_donor**
- [ ] **Step 3: Add phone_verified check in get_current_requester**
- [ ] **Step 4: Verify syntax compiles**

```bash
python -m py_compile app/dependencies.py
```

- [ ] **Step 5: Commit**

```bash
git add app/dependencies.py
git commit -m "fix: require phone verification for donor and requester"
```

### Task 6: Fix bare except in CRUD modules

**Files:**
- Modify: `app/crud/donor.py:20-27`
- Modify: `app/crud/requester.py:16-27`
- Modify: `app/crud/blood_request.py:39-50`
- Modify: `app/crud/chat.py:30-41`

**Interfaces:**
- Consumes: Exception handling
- Produces: Logged warnings.

- [ ] **Step 1: Read each CRUD file**
- [ ] **Step 2: Add logging import**
- [ ] **Step 3: Replace bare except with logging.warning**
- [ ] **Step 4: Verify syntax compiles for each file**

```bash
python -m py_compile app/crud/donor.py
python -m py_compile app/crud/requester.py
python -m py_compile app/crud/blood_request.py
python -m py_compile app/crud/chat.py
```

- [ ] **Step 5: Commit**

```bash
git add app/crud/donor.py app/crud/requester.py app/crud/blood_request.py app/crud/chat.py
git commit -m "fix: log exceptions in CRUD modules instead of swallowing"
```

### Task 7: Handle search.py dead file

**Files:**
- Modify: `app/api/v1/endpoints/search.py`

**Interfaces:**
- Consumes: None
- Produces: Placeholder endpoint.

- [ ] **Step 1: Read current search.py**
- [ ] **Step 2: Add basic search placeholder**
- [ ] **Step 3: Verify syntax compiles**

```bash
python -m py_compile app/api/v1/endpoints/search.py
```

- [ ] **Step 4: Commit**

```bash
git add app/api/v1/endpoints/search.py
git commit -m "fix: add placeholder search endpoint"
```

### Task 8: Update .env.example with variable names

**Files:**
- Modify: `.env.example`

**Interfaces:**
- Consumes: None
- Produces: Documented environment variables.

- [ ] **Step 1: Read current .env.example**
- [ ] **Step 2: Add required variable names**
- [ ] **Step 3: Commit**

```bash
git add .env.example
git commit -m "fix: document required environment variables"
```

### Task 9: Fix setattr pattern in donors endpoint

**Files:**
- Modify: `app/api/v1/endpoints/donors.py:41-43`

**Interfaces:**
- Consumes: `DonorUpdate` fields
- Produces: Explicit field assignment.

- [ ] **Step 1: Read current donors.py**
- [ ] **Step 2: Replace setattr loop with explicit assignment**
- [ ] **Step 3: Verify syntax compiles**

```bash
python -m py_compile app/api/v1/endpoints/donors.py
```

- [ ] **Step 4: Commit**

```bash
git add app/api/v1/endpoints/donors.py
git commit -m "fix: replace setattr with explicit field assignment"
```

### Task 10: Fix SQLAlchemy boolean comparison style

**Files:**
- Modify: `app/api/v1/endpoints/donors.py:70,100`
- Modify: `app/api/v1/endpoints/requesters.py:65,99`
- Modify: `app/api/v1/endpoints/chat.py:131,153,210,216`
- Modify: `app/services/matching.py:34,35`

**Interfaces:**
- Consumes: SQLAlchemy queries
- Produces: Queries using `.is_(True)` / `.is_(False)`.

- [ ] **Step 1: Read each file**
- [ ] **Step 2: Replace `== False` with `.is_(False)`**
- [ ] **Step 3: Replace `== True` with `.is_(True)`**
- [ ] **Step 4: Verify syntax compiles for each file**

```bash
python -m py_compile app/api/v1/endpoints/donors.py
python -m py_compile app/api/v1/endpoints/requesters.py
python -m py_compile app/api/v1/endpoints/chat.py
python -m py_compile app/services/matching.py
```

- [ ] **Step 5: Commit**

```bash
git add app/api/v1/endpoints/donors.py app/api/v1/endpoints/requesters.py app/api/v1/endpoints/chat.py app/services/matching.py
git commit -m "fix: use SQLAlchemy .is_() for boolean comparisons"
```

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-09-17-backend-security-fixes.md`. Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**