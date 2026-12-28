# Draftly — AI-Assisted Development Workflow

## 1. Purpose

AI assistance was used as a development aid during the implementation of Draftly.

The purpose was to accelerate implementation and debugging while keeping the resulting code, architecture, security decisions, and verification under developer review.

AI-generated suggestions were treated as proposals, not as proof that a feature worked.

## 2. Development workflow

The development process followed this cycle:

1. Break assessment requirements into small functional tasks.
2. Define the application structure and API responsibilities.
3. Implement backend models, schemas, and endpoints.
4. Add authentication and server-side authorization.
5. Implement the frontend workflows and editor.
6. Run static analysis and automated tests.
7. Exercise the application manually using separate user roles.
8. Fix issues identified during verification.
9. Prepare documentation and deployment configuration.

## 3. Areas where AI assistance was useful

AI assistance supported:

- Reviewing requirements and translating them into implementation tasks.
- Drafting and refining FastAPI route implementations.
- Reviewing SQLAlchemy model relationships and Pydantic schemas.
- Identifying permission boundary cases.
- Creating test cases for owner, editor, and viewer access.
- Debugging lint, type-checking, and test failures.
- Reviewing frontend component behavior.
- Preparing technical documentation and demonstration steps.

## 4. Human review and validation

The developer reviewed and executed the resulting code.

Important decisions requiring explicit validation included:

- Whether editors could update documents but not manage sharing.
- Whether viewers were prevented from updating documents.
- Whether users without a share could retrieve private documents.
- Whether imported files were validated.
- Whether document edits persisted after navigation.
- Whether the frontend production build completed successfully.

The developer also performed manual browser testing using the owner, editor, and viewer demo accounts.

## 5. Verification evidence

The latest verified checks were:

- Backend Ruff checks: passed.
- Backend pytest: 30 passed.
- Backend application coverage: 91%.
- Frontend ESLint: passed.
- Frontend TypeScript and Vite production build: passed.
- Manual owner/editor/viewer workflow: passed.

## 6. Limitations

AI assistance does not replace code review, security review, production testing, or developer accountability.

The application still requires production deployment validation, persistent database configuration, and further browser-level regression testing.
