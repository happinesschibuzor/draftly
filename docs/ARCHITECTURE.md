# Draftly — Architecture

## 1. Architectural approach

Draftly uses a modular monolith architecture.

The frontend and backend are separate applications. The backend exposes a versioned REST API, while the frontend consumes that API over HTTP.

This keeps the application straightforward to develop and deploy while separating presentation, business rules, persistence, and authentication responsibilities.

## 2. High-level architecture

```text
Browser
  |
  v
React + TypeScript frontend
  |
  | HTTP / JSON / multipart upload
  | JWT Authorization header
  v
FastAPI REST API
  |
  +-- Authentication and authorization
  |
  +-- Document routes
  |
  +-- Sharing and permission checks
  |
  +-- Import validation
  |
  v
SQLAlchemy models
  |
  v
SQLite (local development)
```

## 3. Frontend responsibilities

The React frontend is responsible for:

- Authentication screens and session handling.
- Document dashboard and owned/shared document views.
- Rich-text editing through TipTap.
- Debounced autosaving.
- File selection and upload.
- Sharing dialogs and permission presentation.
- Displaying API validation and authorization errors.

The frontend sends the JWT access token with authenticated API requests.

The frontend does not serve as the authority for access control. The backend independently checks permissions.

## 4. Backend responsibilities

FastAPI provides the application API.

The backend is organized into:

- `app/api/routes`: HTTP endpoints.
- `app/core`: application configuration, database setup, and security.
- `app/models`: SQLAlchemy persistence models.
- `app/schemas`: request and response validation.
- `app/services`: application service layer.

The API uses Pydantic schemas to validate request data and shape responses.

## 5. Data model

### User

Represents an authenticated account.

Important fields include:

- `id`
- `email`
- `full_name`
- `hashed_password`
- `is_active`
- `created_at`

### Document

Represents a document owned by a user.

Important fields include:

- `id`
- `title`
- `content`
- `owner_id`
- `created_at`
- `updated_at`

Document content is stored as structured JSON compatible with TipTap.

### DocumentShare

Connects a document to a user who has been granted access.

Important fields include:

- `id`
- `document_id`
- `user_id`
- `role`
- `created_at`

A uniqueness constraint prevents duplicate share records for the same document and user.

## 6. Authorization model

The backend resolves the current user's effective role for each document.

### Owner

- Can read and update the document.
- Can delete the document.
- Can create, list, update, and remove sharing permissions.

### Editor

- Can read and update the document.
- Cannot delete it.
- Cannot manage sharing permissions.

### Viewer

- Can read the document.
- Cannot update its title or content.
- Cannot delete it or manage sharing.

Users without access receive a not-found response when attempting to retrieve a private document.

This prevents the API from relying on client-side visibility restrictions.

## 7. Authentication

The backend authenticates users using email and password.

Passwords are hashed before storage. Successful authentication returns a JWT access token.

Authenticated frontend requests include the token in the Authorization header.

## 8. Document import

The import endpoint accepts `.txt` and `.md` files.

The backend:

1. Checks the file extension.
2. Enforces the configured upload size limit.
3. Decodes the file as UTF-8.
4. Converts the text into document content nodes.
5. Creates a new document for the authenticated user.

Unsupported file types and invalid text encoding are rejected.

## 9. Persistence

SQLite is used for local development.

The SQLAlchemy data access layer provides a path to configure another relational database for production, such as PostgreSQL.

Production deployment must use persistent database storage. An ephemeral local SQLite file should not be used as the production persistence strategy on a platform that discards local files.

## 10. Reliability and testing

The backend includes integration tests for authentication, document access, sharing, role enforcement, deletion, and file import.

The frontend is checked with ESLint and a TypeScript production build.

Latest verified backend result: 30 passing tests and 91% application coverage.
