import os
from pathlib import Path
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, SecretStr
from supabase import Client, ClientOptions, create_client

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
router = APIRouter()
bearer = HTTPBearer(auto_error=False)
Role = Literal["employee", "hr", "engineer"]
# Translate trusted database labels to the roles in dayglint_rag/manifest.json.
RAG_ROLES: dict[str, Role] = {
    "general": "employee",
    "employee": "employee",
    "engineering": "engineer",
    "engineer": "engineer",
    "hr": "hr",
}


def unauthorized():
    return HTTPException(401, "Invalid credentials or expired session",
                         headers={"WWW-Authenticate": "Bearer"})


def _client(key_name: str):
    url = os.getenv("SUPABASE_URL")
    key = os.getenv(key_name)
    if not url or not key:
        raise HTTPException(503, "Supabase is not configured")
    with httpx.Client(timeout=10) as transport:
        options = ClientOptions(auto_refresh_token=False, persist_session=False,
                                httpx_client=transport)
        yield create_client(url, key, options=options)


def get_client():
    yield from _client("SUPABASE_KEY")


def get_admin():
    yield from _client("SUPABASE_SECRET_KEY")


def token(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> str:
    if not credentials:
        raise unauthorized()
    return credentials.credentials


class Login(BaseModel):
    email: str
    password: SecretStr


@router.post("/login")
def login(body: Login, response: Response, client: Client = Depends(get_client)):
    session = client.auth.sign_in_with_password({
        "email": body.email, "password": body.password.get_secret_value()
    }).session
    if not session:
        raise unauthorized()
    response.headers["Cache-Control"] = "no-store"
    return {"access_token": session.access_token, "token_type": "bearer",
            "expires_in": session.expires_in}


@router.post("/logout", status_code=204)
def logout(jwt: str = Depends(token), client: Client = Depends(get_client)):
    client.auth.admin.sign_out(jwt, scope="local")


def get_user_role(jwt: str = Depends(token), client: Client = Depends(get_client),
                  admin: Client = Depends(get_admin)) -> Role:
    response = client.auth.get_user(jwt)
    user = response.user if response is not None else None
    if user is None or not user.id:
        raise unauthorized()

    # Only the verified Supabase identity can select the role for this request.
    rows = admin.table("user_roles").select("role").eq("id", user.id).execute().data
    role = rows[0].get("role") if len(rows) == 1 and isinstance(rows[0], dict) else None
    if not isinstance(role, str) or role not in RAG_ROLES:
        raise HTTPException(403, "No authorized role")
    return RAG_ROLES[role]
