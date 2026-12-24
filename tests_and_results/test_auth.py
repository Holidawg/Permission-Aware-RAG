import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from supabase import AuthApiError

from backend import auth, main


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.api = TestClient(main.app)
        self.db = Mock()
        self.admin = Mock()
        main.app.dependency_overrides[auth.get_admin] = lambda: self.admin
        main.app.dependency_overrides[auth.get_client] = lambda: self.db
        self.addCleanup(main.app.dependency_overrides.clear)
        self.headers = {"Authorization": "Bearer valid"}
        self.db.auth.get_user.return_value = SimpleNamespace(user=SimpleNamespace(id="alice"))
        self.query = self.admin.table.return_value.select.return_value.eq.return_value

    def chat(self, **data):
        return self.api.post("/chat", headers=self.headers, json={"question": "PTO?", **data})

    def test_requires_token(self):
        self.assertEqual(self.api.post("/chat", json={"question": "PTO?"}).status_code, 401)
        self.db.auth.get_user.side_effect = AuthApiError("Expired", 401, "bad_jwt")
        self.assertEqual(self.chat().status_code, 401)
        self.admin.table.assert_not_called()

    @patch("backend.main.chain_for")
    def test_role_is_read_for_every_request(self, chain):
        chain.return_value.invoke.return_value = "answer"
        for role in ("employee", "hr", "engineer"):
            self.query.execute.return_value.data = [{"role": role}]
            self.assertEqual(self.chat(role="admin").json(), {"answer": "answer"})
            chain.assert_called_with(role)
        self.db.auth.get_user.assert_called_with("valid")
        self.admin.table.assert_called_with("user_roles")
        self.admin.table.return_value.select.return_value.eq.assert_called_with("id", "alice")
        for rows in ([], [{"role": "admin"}]):
            self.query.execute.return_value.data = rows
            self.assertEqual(self.chat().status_code, 403)
        self.assertEqual(chain.call_count, 3)

    def test_session(self):
        self.db.auth.sign_in_with_password.return_value.session = SimpleNamespace(
            access_token="valid", expires_in=3600)
        response = self.api.post("/login", json={"email": "a@example.org", "password": "test"})
        self.assertEqual(response.json()["access_token"], "valid")
        self.assertEqual(self.api.post("/logout", headers=self.headers).status_code, 204)
        self.db.auth.admin.sign_out.assert_called_once_with("valid", scope="local")

    @patch("backend.main.chain_for")
    def test_query_runs_as_verified_user(self, chain):
        self.query.execute.return_value.data = [{"role": "engineer"}]
        chain.return_value.invoke.return_value = "answer"
        response = self.api.post("/query", headers=self.headers,
                                 json={"question": "PTO?", "role": "hr"})
        self.assertEqual(response.json(), {"answer": "answer"})
        chain.assert_called_once_with("engineer")
        chain.return_value.invoke.assert_called_once_with({"question": "PTO?"})

    def test_no_verified_user(self):
        for result in (None, SimpleNamespace(user=None)):
            self.db.auth.get_user.return_value = result
            for path in ("/chat", "/query"):
                response = self.api.post(path, headers=self.headers, json={"question": "PTO?"})
                self.assertEqual(response.status_code, 401)
        self.admin.table.assert_not_called()

    @patch("backend.main.resources")
    def test_database_roles_reach_document_filter(self, resources):
        from langchain_core.runnables import RunnableLambda
        from backend.custom_rag import load_chunks

        _, manifest = load_chunks()
        store, embeddings = Mock(), Mock()
        embeddings.embed_documents.return_value = [[1, 0], [0, 1], [-1, 0]]
        embeddings.embed_query.return_value = [1, 0]
        store.as_retriever.return_value.batch.return_value = []
        resources.return_value = store, manifest, embeddings, RunnableLambda(lambda _: "PTO")
        main.chain_for.cache_clear()
        self.addCleanup(main.chain_for.cache_clear)
        for label, role in [("general", "employee"), ("engineering", "engineer"), ("hr", "hr")]:
            with self.subTest(label=label):
                self.query.execute.return_value.data = [{"role": label}]
                self.assertEqual(self.chat(role="hr").status_code, 200)
                options = store.as_retriever.call_args.kwargs["search_kwargs"]
                expected = {doc["document_id"] for doc in manifest["documents"]
                            if role in doc["allowed_roles"]
                            and doc["classification"] in manifest["roles"][role]}
                self.assertEqual(set(options["filter"]["document_id"]["$in"]), expected)
