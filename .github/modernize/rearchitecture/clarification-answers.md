---
schema: clarification-answers/v1
status: draft
generated_at: "2026-12-01T07:26:55.507Z"
scope: [frontend, backend, generic]
questions_file: clarification-questions.json
---

# Rearchitecture Clarification Answers

> DRAFT — the user has not submitted yet. Do NOT consume these answers.

## 🖥️ Frontend

- **F1** Confirm the React + Vite target and choose the React major version to pin. Vite is the build tool; React is the UI framework.
  - answer: React + Vite (major version not specified)
  - source: user
- **F2** Which component library should the React UI use? Choosing none means build accessible components with CSS and preserve the existing visual style.
  - answer: No component library; custom React/CSS
  - source: user
- **F3** Provide screenshot paths/URLs or confirm there are none and implementation should derive the UI from existing application files. The coordinator will not inspect secret files.
  - answer: _none_
  - source: skipped (required, no default — blocking gap)
- **F4** Confirm how the new frontend should derive its visual design and tokens.
  - answer: Preserve current responsive UI and existing visual style as closely as practical
  - source: user
- **F5** Which accessibility standard should the new UI target?
  - answer: WCAG 2.1 AA
  - source: user
- **F6** Which browser support target should be used?
  - answer: modern evergreen (Chrome, Firefox, Safari, Edge — latest 2 major versions)
  - source: user
- **F7** Confirm the responsive strategy for the new UI.
  - answer: Preserve responsive UI
  - source: user
- **F8** Which internationalization locales are in scope?
  - answer: preserve current locales; keep existing i18n library if present
  - source: default applied
- **F9** Choose a client-side state approach, or leave this to implementation based on the app's requirements.
  - answer: preserve existing pattern if identifiable; otherwise recommend minimal (component state + server-state library)
  - source: user
- **F10** Choose a routing library or allow the implementation to use the standard React router.
  - answer: use the de-facto router for the chosen target framework
  - source: user

## ⚙️ Backend

- **B1** Confirm the FastAPI target and choose whether to use the current stable release compatible with the project's Python runtime or specify a version.
  - answer: FastAPI (version not specified)
  - source: user
- **B2** Which policy should apply to existing external API contracts? The current product is Streamlit; if there are no external API clients, select that and the API can be designed for the new frontend.
  - answer: must preserve
  - source: user
- **B3** Confirm how existing MongoDB collections and saved user data should be handled during the rewrite.
  - answer: Preserve owner-scoped MongoDB persistence and existing saved tracks/playlists/recent history
  - source: user
- **B4** Confirm the Google sign-in/authentication approach. Do not provide credentials or secrets.
  - answer: Preserve secure Google sign-in; do not enable development auth bypass by default
  - source: user
- **B5** Specify API latency/availability targets, or use the existing production baseline without regression.
  - answer: match current production baseline; no regression
  - source: default applied

## 📋 General

- **G1** Confirm the definition of done for this migration.
  - answer: Implement the split Vercel React+Vite / Render FastAPI architecture, preserve the listed existing behaviors as completely as practical, provide configuration/docs/local dev flow, test and validate; do not deploy or commit
  - source: user
- **G2** Confirm exclusions and scope boundaries.
  - answer: Do not deploy externally, request credentials, commit changes, or modify secret files; legacy Streamlit can remain for compatibility
  - source: user
- **G3** How should existing tests be treated while adding validation for the new architecture?
  - answer: must pass
  - source: user
- **G4** Where should the new React/FastAPI deployment architecture be added?
  - answer: in-place (current workspace)
  - source: user
- **G5** Add any additional constraints not already covered, or confirm the prefilled requirements.
  - answer: Respect the request: preserve the requirements.txt UTF-16 encoding/content if feasible while adding deployable API runtime deps separately so Render does not install unrelated packages; do not read/print/modify .env, .streamlit/secrets.toml or other secret values; no git commits; don't add tracking markdown; make React+Vite/Vercel and Python FastAPI/Render split deployable; maintain owner-scoped MongoDB data and production auth; no deployment/credentials.
  - source: user
