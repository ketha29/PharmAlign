"""Details the redesigned case pages show: where quotes sit, file fingerprints, thread notes, question topics."""
import pytest

from .conftest import headers

pytestmark = pytest.mark.seeded


async def test_a_check_names_the_file_page_and_language_of_each_quote(http):
    check = (await http.get("/api/v1/check-results/cr-1042-lbl-02", headers=headers("p-alex"))).json()
    sources = {s["anchor"]: s for s in check["evidence_sources"]}
    assert sources, check["evidence"]
    for e in check["evidence"]:
        s = sources[e["anchor"]]
        assert s["filename"].endswith(".pdf") and s["page"] == int(e["anchor"].rsplit(":p", 1)[1])
    assert {s["language"] for s in sources.values()} == {"en", "ar"}


async def test_a_new_document_keeps_the_file_fingerprint_it_arrived_with(http):
    fingerprint = "sha256:" + "9f3a" * 16
    body = {"documents": [{"filename": "stability-addendum.pdf", "blob_ref": "blob-1043-s2", "language": "en", "file_hash": fingerprint},
                          {"filename": "cover-note.pdf", "blob_ref": "blob-1043-s2b", "language": "en"}], "note": "Stability addendum."}
    seq = await http.post("/api/v1/cases/CASE-1043/sequences", json=body, headers=headers("p-alex", **{"Idempotency-Key": "seq-hash"}))
    assert seq.status_code == 201, seq.text
    docs = {d["id"]: d for d in (await http.get("/api/v1/cases/CASE-1043/documents", headers=headers("p-alex"))).json()["items"]}
    first, second = (docs[i] for i in seq.json()["document_ids"])
    assert first["file_hash"] == fingerprint and second["file_hash"] is None
