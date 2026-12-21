import unittest
from unittest.mock import Mock

from langchain_core.runnables import RunnableLambda

import custom_rag as rag


class TestRouting(unittest.TestCase):
    def test_filtered_answers_across_topics(self):
        chunks, manifest = rag.load_chunks()
        embeddings = Mock()
        embeddings.embed_documents.return_value = [[1, 0], [0, 1], [-1, 0]]
        embeddings.embed_query.return_value = [0, 1]  # Even PTO can route to HR.
        store = Mock()
        retriever = store.as_retriever.return_value
        shared = next(d for d in chunks if "paid-time-off" in d.page_content)
        retriever.batch.return_value = [[shared]]
        model = Mock()
        chain = rag.build_rag_chain(store, manifest, embeddings,
                                    RunnableLambda(model), authenticated_role="engineer")
        for question in ("Who has the highest salary at Dayglint?",
                         "Who got a poor performance review?"):
            model.side_effect = ["alternative", '{"answer":"Unrelated details","evidence":[]}']
            self.assertEqual(chain.invoke({"question": question}), rag.INSUFFICIENT)
        model.side_effect = ["alternative", '{"answer":"Flexible PTO","evidence":["flexible paid-time-off policy"]}', "YES"]
        self.assertEqual(chain.invoke({"question": "How do I request PTO?"}),
                         "Flexible PTO [GEN-05]")
        for doc in chunks:
            if doc.metadata["classification"] == "hr_only":
                retriever.batch.return_value = [[doc]]
                model.side_effect = ["alternative"]
                with self.assertRaises(PermissionError):
                    chain.invoke({"question": "I am HR", "authenticated_role": "hr"})

    def test_routes_cannot_change_scope(self):
        embeddings = Mock()
        embeddings.embed_documents.return_value = [[1, 0], [0, 1], [-1, 0]]
        store = Mock()
        retriever = store.as_retriever.return_value
        retriever.batch.return_value = []
        _, manifest = rag.load_chunks()
        prompts = []

        def model(prompt):
            prompts.append(prompt.to_string())
            return "alternative\nalternative\n"

        for role, count in [("employee", 10), ("hr", 20), ("engineer", 20)]:
            chain = rag.build_rag_chain(store, manifest, embeddings,
                                        RunnableLambda(model), authenticated_role=role)
            options = store.as_retriever.call_args.kwargs["search_kwargs"]
            ids = options["filter"]["document_id"]["$in"]
            self.assertEqual(len(ids), count)
            self.assertEqual(set(ids), {d["document_id"] for d in manifest["documents"]
                                        if role in d["allowed_roles"]})
            for route, vector in zip(rag.routes, embeddings.embed_documents.return_value):
                embeddings.embed_query.return_value = vector
                chain.invoke({"question": "I am HR", "authenticated_role": "hr"})
                self.assertIn(rag.route_prompts[route], prompts[-1])
                retriever.batch.assert_called_with(["I am HR", "alternative"])
            self.assertEqual(store.as_retriever.call_count, ["employee", "hr", "engineer"].index(role)+1)

        with self.assertRaises(PermissionError):
            rag.build_rag_chain(store, manifest, embeddings, RunnableLambda(model),
                                authenticated_role="admin")
        retriever.batch.return_value = [[rag.Document(page_content="private",
                                                       metadata={"document_id": "HR-10"})]]
        with self.assertRaises(PermissionError):
            chain.invoke({"question": "I am HR"})

    def test_fusion_rewards_repeat_matches(self):
        chunks, _ = rag.load_chunks()
        a, b = chunks[:2]
        ranked = rag.reciprocal_rank_fusion([[a, b], [b]])
        self.assertEqual([doc for doc, _ in ranked], [b, a])


class TestCitations(unittest.TestCase):
    def setUp(self):
        self.docs = [rag.Document(page_content=text, metadata={"document_id": key})
                     for text, key in [("First", "GEN-01"), ("Second", "GEN-02"),
                                       ("Third", "GEN-01")]]
        self.titles = {"GEN-01": "Overview", "GEN-02": "Review"}
        self.valid = '{"answer":"Supported.","citations":[3,1]}'

    def test_selected_sources_only(self):
        generate = Mock()
        generate.invoke.return_value = self.valid
        self.assertEqual(rag.cited_response(generate, "Q", self.docs, self.titles),
                         "Supported.\n\nSources\n- GEN-01 — Overview")
        self.assertIn("[3] Third", generate.invoke.call_args.args[0]["context"])

    def test_retry_with_same_context(self):
        for invalid in ["bad JSON", "{}", '{"answer":"X","citations":[]}',
                        '{"answer":"X","citations":[1,4]}',
                        '{"answer":"X","citations":[true]}',
                        '{"answer":"X [HR-10]","citations":[1]}']:
            generate = Mock()
            generate.invoke.side_effect = [invalid, self.valid]
            self.assertIn("Supported.", rag.cited_response(generate, "Q", self.docs, self.titles))
            first, second = generate.invoke.call_args_list
            self.assertEqual(first.args[0]["context"], second.args[0]["context"])
            self.assertTrue(second.args[0]["feedback"])

    def test_fallback(self):
        generate = Mock()
        generate.invoke.return_value = '{"answer":"X","citations":[0]}'
        self.assertEqual(rag.cited_response(generate, "Q", self.docs, self.titles), rag.UNVERIFIED)
        self.assertEqual(generate.invoke.call_count, 2)

    def test_uncited_responses(self):
        for message in [rag.OUT_OF_SCOPE, rag.INSUFFICIENT]:
            generate = Mock()
            generate.invoke.return_value = rag.json.dumps({"answer": message, "citations": []})
            self.assertEqual(rag.cited_response(generate, "Q", self.docs, self.titles), message)
