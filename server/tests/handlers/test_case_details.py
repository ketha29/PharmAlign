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


async def test_a_resolved_thread_keeps_its_note_and_can_be_reopened(http):
    opened = await http.post("/api/v1/cases/CASE-1045/threads", json={"target": {"type": "case", "ref": "CASE-1045"}, "text": "Is the stability report attached?"}, headers=headers("p-alex"))
    thread = opened.json()
    done = await http.post(f"/api/v1/threads/{thread['id']}/resolve", json={"note": "Plant 2 on both."}, headers=headers("p-alex"))
    assert done.json()["resolution_note"] == "Plant 2 on both."
    listed = {t["id"]: t for t in (await http.get("/api/v1/cases/CASE-1045/threads", headers=headers("p-alex"))).json()["items"]}
    assert listed[thread["id"]]["resolution_note"] == "Plant 2 on both."

    empty = await http.post(f"/api/v1/threads/{thread['id']}/reopen", json={"reason": ""}, headers=headers("p-alex"))
    assert empty.status_code == 422
    again = await http.post(f"/api/v1/threads/{thread['id']}/reopen", json={"reason": "The new sequence changed it."}, headers=headers("p-alex"))
    body = again.json()
    assert again.status_code == 200, again.text
    assert body["status"] == "open" and body["resolution_note"] is None and body["comments"][-1]["text"] == "The new sequence changed it."
    gate = (await http.get("/api/v1/cases/CASE-1045/promotion-check", headers=headers("p-alex"))).json()
    assert any(g["guard"] == "no_open_threads" and not g["passed"] for g in gate["guards"])
    twice = await http.post(f"/api/v1/threads/{thread['id']}/reopen", json={"reason": "Again."}, headers=headers("p-alex"))
    assert twice.status_code == 409
