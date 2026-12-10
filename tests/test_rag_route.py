"""Tests des routes /v1/rag non couvertes par le kit : ingestion et cas 503 (TP7).

Index, embedding et ingestion sont factices : aucun modèle ni serveur Ollama n'est requis.
Complète tests/test_rag.py, qui couvre déjà /ask et /stats.
"""
from __future__ import annotations

from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.rag_router import router


def _client(rag: object | None = None) -> TestClient:
    app = FastAPI()
    app.include_router(router)
    if rag is not None:
        app.state.rag = rag
    return TestClient(app)


def test_ask_sans_pipeline_repond_503() -> None:
    """Sans app.state.rag, la route répond 503 au lieu de planter."""
    r = _client().post("/v1/rag/ask", json={"question": "une question"})
    assert r.status_code == 503
    assert r.json()["detail"] == "RAG non initialisé"


def test_ingest_sans_pipeline_repond_503() -> None:
    r = _client().post("/v1/rag/ingest")
    assert r.status_code == 503
    assert r.json()["detail"] == "RAG non initialisé"


def test_stats_sans_pipeline_repond_503() -> None:
    r = _client().get("/v1/rag/stats")
    assert r.status_code == 503
    assert r.json()["detail"] == "RAG non initialisé"


def test_ingest_relance_l_ingestion(monkeypatch) -> None:
    """POST /v1/rag/ingest délègue à rag.ingest.ingerer et renvoie le bilan et le total."""

    class FauxCol:
        name = "faux"

        def count(self) -> int:
            return 12

    col = FauxCol()
    emb = object()
    rag = SimpleNamespace(retriever=SimpleNamespace(col=col, emb=emb))
    recu: dict[str, object] = {}

    def faux_ingerer(*, col, emb):
        recu["col"], recu["emb"] = col, emb
        return {"TP1.md": {"chunks": 12, "tronques": 0}}

    monkeypatch.setattr("rag.ingest.ingerer", faux_ingerer)
    r = _client(rag).post("/v1/rag/ingest")
    assert r.status_code == 200
    assert recu["col"] is col and recu["emb"] is emb
    assert r.json() == {"fichiers": {"TP1.md": {"chunks": 12, "tronques": 0}}, "total": 12}


def test_ask_avec_pipeline_renvoie_reponse_et_sources() -> None:
    rag = SimpleNamespace(ask=lambda question, k, tp: {
        "answer": {
            "reponse": "Réponse fondée",
            "citations": [{"source": "TP1.md", "section": "Cours", "extrait": "un extrait"}],
            "confiance": 0.8,
            "hors_corpus": False,
        },
        "hits": [{"source": "TP1.md", "section": "Cours", "score": 0.8123}],
        "llm_appele": True,
        "citations_rejetees": 0,
        "latence_s": 0.2,
    })
    r = _client(rag).post("/v1/rag/ask", json={"question": "une question"})
    assert r.status_code == 200
    assert r.json()["sources"] == [{"source": "TP1.md", "section": "Cours", "score": 0.81}]
    assert r.json()["answer"]["reponse"] == "Réponse fondée"


def test_stats_renvoie_etat_de_l_index() -> None:
    col = SimpleNamespace(name="cours", count=lambda: 139)
    rag = SimpleNamespace(
        retriever=SimpleNamespace(col=col),
        llm=SimpleNamespace(config=SimpleNamespace(model="qwen2.5:3b", is_local=True)),
    )
    r = _client(rag).get("/v1/rag/stats")
    assert r.status_code == 200
    assert r.json() == {"collection": "cours", "chunks": 139, "modele_llm": "qwen2.5:3b", "local": True}
