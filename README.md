# Module 13: JWT Login & Registration with Client-Side Validation & Playwright E2E

Full-stack FastAPI web application implementing JWT-based user authentication (`/auth/register`, `/auth/login`, `/auth/token`), responsive Tailwind CSS front-end forms (`/register` and `/login`) with client-side validation and `localStorage` token management, end-to-end browser testing with Playwright, and an automated GitHub Actions CI/CD pipeline with Trivy security scanning and multi-architecture Docker Hub deployment.

- **GitHub Repository:** [https://github.com/venki2005/module13_is601_assignment](https://github.com/venki2005/module13_is601_assignment)
- **Docker Hub Repository:** [https://hub.docker.com/r/venki2005/module13_is601_assignment](https://hub.docker.com/r/venki2005/module13_is601_assignment)

---

## Architecture & Project Structure

```text
module13_is601_assignment/
├── .github/workflows/test.yml      # GitHub Actions CI/CD (Postgres + pytest + Playwright + Trivy + Docker Hub)
├── app/
│   ├── auth/
│   │   ├── dependencies.py         # JWT Bearer dependency & active user validation
│   │   ├── jwt.py                  # Password hashing (bcrypt) & JWT token creation/decoding
│   │   └── redis.py                # Token blacklist utilities
│   ├── core/config.py              # Application settings & environment variables
│   ├── models/
│   │   ├── calculation.py          # Polymorphic SQLAlchemy Calculation models
│   │   └── user.py                 # SQLAlchemy User model (register, authenticate, verify_token)
│   ├── schemas/
│   │   ├── calculation.py          # Pydantic schemas for BREAD calculation endpoints
│   │   ├── token.py                # Pydantic TokenResponse & TokenType schemas
│   │   └── user.py                 # Pydantic v2 UserCreate, UserLogin, UserResponse schemas
│   ├── database.py                 # SQLAlchemy engine & session management
│   ├── database_init.py            # Database table initialization script
│   └── main.py                     # FastAPI routes (web pages, /auth/*, /calculations/*)
├── templates/
│   ├── layout.html                 # Base Jinja2 + Tailwind CSS layout
│   ├── index.html                  # Landing page
│   ├── register.html               # Registration form with client-side validation
│   ├── login.html                  # Login form with client-side validation & localStorage JWT storage
│   └── dashboard.html              # Authenticated user dashboard
├── tests/
│   ├── unit/                       # Unit tests
│   ├── integration/                # PostgreSQL & SQLAlchemy integration tests
│   └── e2e/
│       ├── test_auth_e2e.py        # Playwright E2E UI tests (positive & negative auth flows)
│       └── test_fastapi_calculator.py # End-to-end API & BREAD calculation tests
├── .trivyignore                    # Trivy CVE suppression policy for transitive dependencies
├── docker-compose.yml              # Multi-container setup (FastAPI web, PostgreSQL 17, pgAdmin)
├── Dockerfile                      # Production Python 3.10-slim non-root container image
├── requirements.txt                # Pinned Python dependencies
└── REFLECTION.md                   # Module 13 development & testing reflection
```

---

## Core Features Implemented

1. **JWT Authentication Endpoints (`app/main.py`, `app/schemas/user.py`, `app/models/user.py`):**
   - `POST /auth/register`: Validates `first_name`, `last_name`, `username`, `email`, `password`, and `confirm_password` via Pydantic v2 (`UserCreate`), enforces strong password rules (minimum 8 characters, uppercase, lowercase, digit, and special character), checks for duplicate usernames/emails (`400 Bad Request`), hashes passwords with `bcrypt`, and persists the user (`201 Created`).
   - `POST /auth/login`: Authenticates username or email credentials against stored `bcrypt` hashes, returning signed JWT `access_token` and `refresh_token` payloads (`200 OK`) or `401 Unauthorized` on invalid credentials.
   - `POST /auth/token`: OAuth2 form-compatible login endpoint for Swagger UI (`/docs`).

2. **Front-End Pages & Client-Side Validation (`templates/register.html`, `templates/login.html`):**
   - **Registration (`/register`):** Validates username length (`>= 3`), email format, password complexity, and password confirmation matching in JavaScript prior to submission. Displays styled `#errorAlert` or `#successAlert` banners and redirects to `/login` upon registration.
   - **Login (`/login`):** Validates required credentials client-side, submits JSON to `/auth/login`, stores `access_token`, `refresh_token`, `token_expires`, `user_id`, and `username` in browser `localStorage`, and redirects to `/dashboard`.

3. **Playwright End-to-End Testing (`tests/e2e/test_auth_e2e.py`):**
   - **Positive Registration & Login:** Registers a unique user via `/register`, verifies the `201` response and success alert, follows the redirect to `/login`, logs in, verifies the `200` response, and confirms `access_token` is stored in `localStorage`.
   - **Negative Short Password Registration:** Submits a short password (`Short1!`) on `/register` and verifies the UI displays the client-side password validation error in `#errorAlert`.
   - **Negative Invalid Credentials Login:** Attempts login with an incorrect password on `/login` and asserts both the `401 Unauthorized` server response and the `#errorAlert` error message.

4. **CI/CD Pipeline & Security Scanning (`.github/workflows/test.yml`):**
   - Runs automatically on every push and pull request to `main` on `ubuntu-24.04`.
   - Spins up a `postgres:17` service container, installs dependencies and Playwright Chromium, and runs `pytest tests/unit/`, `pytest tests/integration/`, and `pytest tests/e2e/`.
   - Builds the Docker image, runs an Aqua Trivy vulnerability scan (`CRITICAL` and `HIGH` severity), and pushes multi-architecture images (`linux/amd64`, `linux/arm64`) to `venki2005/module13_is601_assignment:latest` on Docker Hub.

---

## Prerequisites

- **Git** (with SSH configured for GitHub)
- **Python 3.10+** (or Conda)
- **Docker & Docker Compose** (Docker Desktop for Mac/Windows or Docker Engine for Linux)

---

## Running the Application & Front-End

### Option 1: Run with Docker Compose (Recommended)

1. **Clone the repository:**

   ```bash
   git clone git@github.com:venki2005/module13_is601_assignment.git
   cd module13_is601_assignment
   ```

2. **Build and start all containers (`web`, `db`, and `pgadmin`):**

   ```bash
   docker compose up -d --build
   ```

3. **Verify the application is healthy:**

   ```bash
   curl http://127.0.0.1:8000/health
   ```

4. **Open the front-end pages in your browser:**
   - **Home Page:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - **Registration Page:** [http://127.0.0.1:8000/register](http://127.0.0.1:8000/register)
   - **Login Page:** [http://127.0.0.1:8000/login](http://127.0.0.1:8000/login)
   - **Dashboard Page:** [http://127.0.0.1:8000/dashboard](http://127.0.0.1:8000/dashboard)
   - **Interactive API Docs (Swagger):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
   - **pgAdmin Database UI:** [http://127.0.0.1:5050](http://127.0.0.1:5050) (`admin@example.com` / `admin`)

5. **Stop the containers when finished:**
   ```bash
   docker compose down
   ```

### Option 2: Pull and Run Directly from Docker Hub

You can pull the pre-built multi-architecture image directly from Docker Hub:

```bash
docker pull venki2005/module13_is601_assignment:latest
```

---

## Running Unit, Integration, and Playwright E2E Tests

1. **Ensure PostgreSQL is running** (e.g., via Docker Compose):

   ```bash
   docker compose up -d db
   ```

2. **Create and activate a Python 3.10+ virtual environment and install dependencies:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate        # macOS/Linux
   # venv\Scripts\activate.bat     # Windows

   pip install --upgrade pip
   pip install -r requirements.txt
   playwright install chromium
   ```

3. **Set database environment variables and run the test suites:**

   ```bash
   export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fastapi_db"
   export TEST_DATABASE_URL="postgresql://postgres:postgres@localhost:5432/fastapi_test_db"

   # Run unit tests with coverage
   pytest tests/unit/ --cov=app

   # Run database & authentication integration tests
   pytest tests/integration/

   # Run Playwright E2E tests (headless)
   pytest tests/e2e/ -v
   ```

4. **Run Playwright E2E tests in headed browser mode (optional visual debugging):**
   ```bash
   pytest tests/e2e/ -v --headed --slowmo 300
   ```

---

## Submission & Grading Artifacts

- **GitHub Repository:** [https://github.com/venki2005/module13_is601_assignment](https://github.com/venki2005/module13_is601_assignment)
- **Docker Hub Image:** [https://hub.docker.com/r/venki2005/module13_is601_assignment](https://hub.docker.com/r/venki2005/module13_is601_assignment)
- **Reflection Document:** See `REFLECTION.md` in the root of this repository for key development insights, validation synchronization, and CI/CD troubleshooting takeaways.
