import unittest
from unittest.mock import Mock

from langchain_core.runnables import RunnableLambda

import backend.custom_rag as rag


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
            model.side_effect = ["alternative", rag.INSUFFICIENT]
            self.assertEqual(chain.invoke({"question": question}), rag.INSUFFICIENT)
        model.side_effect = ["alternative", "Flexible PTO [GEN-05]"]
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


class TestAnswers(unittest.TestCase):
    def setUp(self):
        chunks, manifest = rag.load_chunks()
        self.price = next(d for d in chunks if "$59.99/year" in d.page_content)
        embeddings = Mock()
        embeddings.embed_documents.return_value = [[1, 0], [0, 1], [-1, 0]]
        embeddings.embed_query.return_value = [1, 0]
        store = Mock()
        self.retriever = store.as_retriever.return_value
        self.retriever.batch.return_value = [[self.price]]
        self.model = Mock()
        self.chain = rag.build_rag_chain(store, manifest, embeddings,
                                         RunnableLambda(self.model), authenticated_role="engineer")
        self.request = {"question": "How much does Dayglint Plus cost annually in the US?"}

    def test_plain_text_price_and_citation(self):
        answer = "Dayglint Plus costs $59.99 annually in the US. [GEN-01]"
        self.model.side_effect = ["annual pricing", answer]
        self.assertEqual(self.chain.invoke(self.request), answer)
        context = self.model.call_args.args[0].to_string()
        self.assertIn("[Source: GEN-01]", context)
        self.assertIn("$59.99/year", context)
        self.assertEqual(self.model.call_count, 2)

    def test_empty_retrieval_skips_answer_generation(self):
        self.retriever.batch.return_value = []
        self.model.side_effect = ["annual pricing"]
        self.assertEqual(self.chain.invoke(self.request), rag.INSUFFICIENT)
        self.model.assert_called_once()

    def test_uncited_responses(self):
        for message in [rag.OUT_OF_SCOPE, rag.INSUFFICIENT]:
            self.model.side_effect = ["alternative", message]
            self.assertEqual(self.chain.invoke(self.request), message)

    def test_missing_citation_retries_with_retrieved_sources(self):
        answer = "Plus costs $59.99/year."
        self.model.side_effect = ["pricing", answer, answer + " [GEN-01]"]
        self.assertEqual(self.chain.invoke(self.request), answer + " [GEN-01]")

    def test_unverified_citations_are_rejected(self):
        self.model.side_effect = ["pricing", "Price [HR-09]", "Price [GEN-99]"]
        self.assertEqual(self.chain.invoke(self.request), rag.INSUFFICIENT)
