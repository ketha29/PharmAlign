"""The library list the redesigned pages read: descriptions, one row per document with its status here."""
import pytest

from .conftest import headers

pytestmark = pytest.mark.seeded

NEW = {"title": "Guidance on stability testing for hot climates", "issuer": "Example Authority", "jurisdiction": "UAE", "shelf": "country",
       "doc_type": "guideline", "language": "en", "update_pattern": "versioned", "description": "Storage conditions for zone IVb."}


async def test_a_document_keeps_its_one_line_description(http):
    made = await http.post("/api/v1/documents", json=NEW, headers=headers("p-jordan", **{"Idempotency-Key": "doc-desc"}))
    assert made.status_code == 201, made.text
    got = (await http.get(f"/api/v1/documents/{made.json()['id']}", headers=headers("p-jordan"))).json()
    assert got["description"] == "Storage conditions for zone IVb."


async def test_recently_cited_lists_library_documents_the_checks_rely_on_latest_first(http):
    rows = (await http.get("/api/v1/workspaces/ws-ae/recently-cited?limit=50", headers=headers("p-alex"))).json()["items"]
    assert rows and all(r["citations"] >= 1 for r in rows)
    assert [r["last_cited_at"] for r in rows] == sorted((r["last_cited_at"] for r in rows), reverse=True)
    assert not any(r["document_id"].startswith("d-") for r in rows)  # dossier files are not library documents
    assert len((await http.get("/api/v1/workspaces/ws-ae/recently-cited", headers=headers("p-alex"))).json()["items"]) <= 10
