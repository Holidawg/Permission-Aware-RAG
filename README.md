# Permission-Aware-RAG
Check the Wiki to understand each file + learn more about how this specific RAG chain was built and why I made the decisions I made. 

## Supabase authentication

1. From the repository root, use the existing RAG environment and run
   `.venv/bin/python -m pip install -r backend/auth-requirements.txt`.
2. In the root `.env`, set `SUPABASE_URL` to the project URL and `SUPABASE_KEY`
   to its publishable or legacy anon key. Set SUPABASE_SECRET_KEY in the backend
   environment only. Never expose it in the frontend.
3. Use the existing `public.user_roles` table. Restrict role changes to administrators.
4. Assign each confirmed Supabase Auth user exactly one row with their Auth UUID
   in `id` and `general`, `engineering`, or `hr` in `role`. These map to the RAG roles
   `employee`, `engineer`, and `hr` respectively. Missing roles return HTTP 403.
5. Start Ollama with the models `nomic-embed-text` and `llama3.2:3b` installed.
   Run `.venv/bin/python -m uvicorn backend.main:app --reload`.

### Test at http://127.0.0.1:8000/docs

- Execute POST /login with email and password. Copy the access_token into
  **Authorize** without the Bearer prefix. Use HTTPS outside localhost.
- Execute POST /chat with `{"question":"When is the winter recharge?"}`.
  The first chat builds the document index. Each request checks the user's current role.
- Execute POST /logout and clear the token in **Authorize**. Logout revokes the
  current refresh session. Issued access tokens may remain valid until expiry.
  Sign in again after expiry. This API does not return refresh tokens.

## Employee workspace

Build the React screens with `cd frontend && npm ci && npm run build`.
From the repository root start `.venv/bin/python -m uvicorn backend.main:app --reload`
and open http://127.0.0.1:8000/app/. FastAPI mounts the built files at startup.
For UI development, run `npm run dev` in frontend with FastAPI running on port 8000.
The development proxy and production mount keep browser requests on the same origin.

The token and conversation are in memory. Refreshing clears both locally.
Use the sign-out button to request server logout. With Chrome installed and
the built app running, `node frontend/check.mjs` checks the UI with mocked sessions.

### Test app at http://127.0.0.1:8000/app
