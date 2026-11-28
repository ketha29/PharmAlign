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
