"""Run from the project root with .venv/bin/python -m tests_and_results.live_auth."""
import argparse
from contextlib import closing
from getpass import getpass
import re
import sys

import httpx

from backend.auth import get_admin, get_client

CASES = {
    "general": ("What does Dayglint do and how much does Plus cost annually in the US?", "GEN-01"),
    "engineering": ("What are November direct infrastructure costs and the January cost target?", "ENG-07"),
    "hr": ("What is Cedar Bridge and when does the interview phase start?", "HR-09"),
}


def check(api, client, account, role):
    password = getpass(f"{role} password (hidden): ")
    if not password:
        print(role, "SKIPPED")
        return False
    login = api.post("/login", json={"email": account.email, "password": password})
    del password
    login.raise_for_status()
    jwt = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {jwt}"}
    try:
        verified = client.auth.get_user(jwt)
        if verified is None or verified.user.id != account.id:
            print(role, "FAIL: unexpected identity")
            return False
        print(role, "login and identity OK. Waiting for chat...", flush=True)
        question, source = CASES[role]
        result = api.post("/chat", json={"question": question}, headers=headers)
        result.raise_for_status()
        citations = set(re.findall(r"\[((?:GEN|HR|ENG)-\d+)\]", result.json()["answer"]))
        allowed = {"GEN", source.split("-")[0]}
        passed = source in citations and all(c.split("-")[0] in allowed for c in citations)
        print(role, "chat OK" if passed else f"chat needs review; expected {source}",
              "citations:", sorted(citations))
    finally:
        logout = api.post("/logout", headers=headers)
        logout.raise_for_status()
        print(role, "logout", logout.status_code)
    return passed and logout.status_code == 204


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--roles", nargs="+", choices=CASES, default=list(CASES))
    args = parser.parse_args()
    if not args.preflight and not sys.stdin.isatty():
        sys.exit("Run in an interactive terminal for hidden password entry.")
    with (httpx.Client(base_url="http://127.0.0.1:8000", trust_env=False, timeout=300) as api,
          closing(get_admin()) as admins, closing(get_client()) as clients):
        admin, client = next(admins), next(clients)
        api.get("/").raise_for_status()
        if api.post("/chat", json={"question": "test"}).status_code != 401:
            sys.exit("Expected anonymous chat to be rejected.")
        passed = 0
        for role in args.roles:
            try:
                rows = admin.table("user_roles").select("id").eq("role", role).execute().data
                if len(rows) != 1:
                    print(role, "expected exactly one test account")
                    continue
                account = admin.auth.admin.get_user_by_id(rows[0]["id"]).user
                if not account or not account.email or not account.email_confirmed_at:
                    print(role, "missing confirmed email")
                    continue
                print(role, "account ready")
                if args.preflight or check(api, client, account, role):
                    passed += 1
            except httpx.HTTPStatusError as exc:
                print(role, exc.request.url.path, "HTTP", exc.response.status_code)
            except Exception as exc:
                # Avoid printing credentials, response bodies or signed URLs.
                print(role, "failed:", type(exc).__name__)
        print("Preflight" if args.preflight else "Live checks", f"{passed}/{len(args.roles)} passed")
        return int(passed != len(args.roles))


if __name__ == "__main__":
    sys.exit(main())
