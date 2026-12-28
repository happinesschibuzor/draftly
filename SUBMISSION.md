# Draftly — Assessment Submission

## Project

**Name:** Draftly  
**Description:** Lightweight collaborative document editor with role-based sharing.

## Deliverables

- [x] Backend implementation
- [x] Frontend implementation
- [x] Authentication
- [x] Document creation and editing
- [x] Rich-text editor
- [x] TXT and Markdown import
- [x] Owner, editor, and viewer permissions
- [x] Document sharing
- [x] Backend automated tests
- [x] Frontend lint and production build
- [x] Architecture documentation
- [x] AI workflow documentation
- [ ] Production deployment
- [ ] Public live application URL
- [ ] Walkthrough recording
- [ ] Screenshots or demo GIF
- [ ] Final Google Drive submission folder

## Verification results

### Backend

- Ruff: passed.
- Pytest: 30 passed.
- Application coverage: 91%.

### Frontend

- ESLint: passed.
- TypeScript build: passed.
- Vite production build: passed.

### Manual verification

- Owner can create, rename, edit, and reopen documents.
- Imported Markdown content was verified.
- Editor can edit a shared document.
- Editor cannot manage sharing or delete the document.
- Viewer can read a shared document.
- Viewer cannot edit, share, or delete the document.
- An editor does not see a document shared only with another user.

## Demo accounts

All accounts use the assessment demo password configured in the local seed script.

| Role | Email |
|---|---|
| Owner | owner@draftly.demo |
| Editor | editor@draftly.demo |
| Viewer | viewer@draftly.demo |

Do not use these demo credentials in a public production environment.

## Submission links

**Live application:** [Add deployed URL]

**API documentation:** [Add deployed API docs URL]

**Walkthrough video:** [Add video URL]

**Source repository:** [Add repository URL]

**Google Drive folder:** [Add shared folder URL]

## Known limitations

- Real-time collaborative editing is not implemented.
- Document version history is not implemented.
- Production deployment and persistent hosted database configuration remain outstanding.
- Frontend bundle code splitting remains a performance improvement.

## Final review

Before submission:

- [ ] Replace all placeholder links.
- [ ] Confirm deployment is accessible.
- [ ] Confirm production database persistence.
- [ ] Remove or replace demo credentials in production.
- [ ] Record and review the walkthrough.
- [ ] Upload source code and documentation.
- [ ] Include screenshots or a demo GIF.
- [ ] Confirm the Google Drive sharing permissions.
