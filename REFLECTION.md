# Module 13 Reflection: JWT Authentication, Client-Side Validation & Playwright E2E Testing

## Overview
In Module 13, I extended the containerized FastAPI and PostgreSQL calculations application by connecting the JWT authentication endpoints (`/auth/register` and `/auth/login`) to interactive front-end registration and login pages (`/register` and `/login`), validating end-to-end browser behavior with Playwright, and maintaining an automated GitHub Actions CI/CD pipeline with Trivy security scanning and Docker Hub deployment (`venki2005/module13_is601_assignment`).

## Key Experiences & Technical Takeaways

1. **Aligning Client-Side and Server-Side Validation:**
   Integrating `templates/register.html` with the Pydantic v2 `UserCreate` schema highlighted how important it is to keep front-end and back-end validation rules synchronized. Initially, the back-end schema required at least one special character in addition to uppercase, lowercase, digit, and 8-character length rules, whereas the front-end check omitted the special-character rule. When a password without a special character bypassed client-side validation, FastAPI returned a `422 Unprocessable Entity` response with `detail` structured as a list of validation error objects rather than a single string. Updating the JavaScript regex to match the Pydantic rules—and safely parsing array-based `detail` payloads—prevented `[object Object]` UI errors and provided immediate, clear feedback to users.

2. **Designing Deterministic Playwright E2E Tests:**
   Writing Playwright tests (`tests/e2e/test_auth_e2e.py`) for both positive flows (valid registration, timed redirect to `/login`, valid login, and `localStorage` JWT persistence) and negative flows (client-side short-password rejection and `401 Unauthorized` server responses on incorrect passwords) required careful handling of asynchronous UI transitions and test data isolation. Using `novalidate` on HTML forms allowed Playwright to assert consistently against custom DOM alert banners (`#errorAlert` and `#successAlert`), while generating unique UUID-based usernames and emails per test run ensured tests remained idempotent across local runs and CI pipelines.

3. **Environment Parity & CI/CD Pipeline Hardening:**
   Running the full test and security pipeline in GitHub Actions uncovered several real-world DevOps environment discrepancies:
   - **Dependency Compatibility:** Pinning `bcrypt==4.0.1` alongside `passlib==1.7.4` resolved `MissingBackendError` failures between local and containerized Python environments.
   - **Runner OS Alignment:** Pinning GitHub Actions runners to `ubuntu-24.04` ensured `playwright install --with-deps chromium` installed browser dependencies reliably.
   - **Container Security Scanning:** Configuring Trivy in the CI security stage surfaced transitive dependency CVEs in base packages, demonstrating how `.trivyignore` policies and automated image gates protect production Docker Hub releases (`venki2005/module13_is601_assignment`).

## Conclusion
Combining layered Pydantic validation, stateless JWT storage in `localStorage`, automated Playwright browser testing, and gated GitHub Actions deployments created a reliable foundation for Module 14, where authenticated front-end BREAD operations for calculations will consume these stored JWT bearer tokens.
