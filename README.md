# Draftly

Draftly is a lightweight collaborative document editor built with React, TypeScript, FastAPI, and SQLAlchemy.

It allows users to create, edit, import, and share documents with role-based permissions.

## Features

- User registration and authentication.
- JWT-based authenticated API requests.
- Create, rename, edit, and delete documents.
- Rich-text editing powered by TipTap.
- Bold, italic, underline, headings, and lists.
- Import `.txt` and `.md` files.
- Share documents with other registered users.
- Three access levels:
  - Owner: full document control.
  - Editor: read and update document content.
  - Viewer: read-only access.
- Dashboard filters for owned and shared documents.
- Autosaving and persistent document content.
- Server-side authorization checks.
- Responsive application interface.

## Technology stack

### Frontend
- React
- TypeScript
- Vite
- TipTap
- Axios
- React Router
- Lucide React

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- SQLite for local development
- JWT authentication
- Passlib password hashing
- Pytest and Ruff

## Project structure

```text
draftly/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   ├── uploads/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   ├── e2e/
│   └── package.json
├── docs/
├── screenshots/
├── README.md
├── SUBMISSION.md
└── WALKTHROUGH.txt
```

## Local setup

### Requirements

- Python 3.13+
- uv
- Node.js and npm

### 1. Backend

Open a terminal:

```powershell
cd backend
uv sync
```

Configure the backend environment using the settings defined in `app/core/config.py`. In particular, set a secure `SECRET_KEY` for non-development environments.

Seed the demo accounts:

```powershell
uv run python -m app.seed
```

Start the API:

```powershell
uv run uvicorn app.main:app --reload
```

The API runs at:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

Health endpoint:

http://localhost:8000/api/v1/health

### 2. Frontend

Open another terminal:

```powershell
cd frontend
npm install
```

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://localhost:8000
```

Start the frontend:

```powershell
npm run dev
```

Open:

http://localhost:5173

## Demo accounts

All demo accounts use the password:

`DraftlyDemo123!`

| Role | Email |
|---|---|
| Owner | owner@draftly.demo |
| Editor | editor@draftly.demo |
| Viewer | viewer@draftly.demo |

Use these accounts only in the local demo environment.

## API overview

The API is versioned under `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate |
| GET | `/auth/me` | Get current user |
| GET | `/documents` | List accessible documents |
| POST | `/documents` | Create a document |
| GET | `/documents/{id}` | Retrieve a document |
| PATCH | `/documents/{id}` | Update a document |
| DELETE | `/documents/{id}` | Delete an owned document |
| POST | `/documents/import` | Import TXT or Markdown |
| POST | `/documents/{id}/shares` | Share a document |
| GET | `/documents/{id}/shares` | List document shares |
| DELETE | `/documents/{id}/shares/{share_id}` | Remove a share |

All document operations require authentication.

The backend enforces document access permissions. Hiding frontend controls is not the only authorization mechanism.

## Permission model

| Action | Owner | Editor | Viewer |
|---|---:|---:|---:|
| Read document | Yes | Yes | Yes |
| Edit document | Yes | Yes | No |
| Delete document | Yes | No | No |
| Manage sharing | Yes | No | No |

Users who have not been granted access cannot retrieve a private document.

## Testing

### Backend

```powershell
cd backend
uv run ruff check app tests
uv run pytest -v --cov=app --cov-report=term-missing
```

### Frontend

```powershell
cd frontend
npm run lint
npm run build
```

### Latest verified results

- Backend: 30 tests passed.
- Backend application coverage: 91%.
- Ruff: all checks passed.
- Frontend ESLint: passed.
- Frontend TypeScript and production build: passed.

The frontend build currently reports a non-blocking large JavaScript chunk warning.

## Architecture

See [Architecture](docs/ARCHITECTURE.md).

## AI-assisted development

See [AI Workflow](docs/AI_WORKFLOW.md).

## Known limitations and future improvements

- Real-time simultaneous collaboration is not implemented.
- Document version history and restore are not implemented.
- Production deployment and persistent hosted database configuration must be completed before public use.
- The frontend production bundle can be optimized through code splitting.
- Additional browser-level automated tests would strengthen regression coverage.

## Security notes

- Use a strong, unique JWT secret outside development.
- Do not publish real credentials or `.env` files.
- Use HTTPS in production.
- Configure production CORS origins explicitly.
- Use a persistent production database and durable file storage where required.
- Demo credentials are for assessment demonstration only.
