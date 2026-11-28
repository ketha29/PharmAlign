"""What people report from other pages: a possible gap from a no-source answer."""
import pytest

from .conftest import headers

pytestmark = pytest.mark.seeded


async def test_reporting_the_same_question_twice_counts_one_signal_and_tells_the_process_owner(http):
    body = {"question": "Are nicotine  vaping liquids allowed?", "searches": ["nicotine vaping liquids", "e-liquid registration"]}
    first = await http.post("/api/v1/workspaces/ws-ae/gap-signals", json=body, headers=headers("p-alex", **{"Idempotency-Key": "gap-1"}))
    assert first.status_code == 201, first.text
    again = await http.post("/api/v1/workspaces/ws-ae/gap-signals", json={**body, "question": "are nicotine vaping liquids allowed?"}, headers=headers("p-dana", **{"Idempotency-Key": "gap-2"}))
    assert again.json()["id"] == first.json()["id"] and again.json()["count"] == 2 and again.json()["kind"] == "no_source"
    signals = (await http.get("/api/v1/workspaces/ws-ae/gap-signals", headers=headers("p-sam"))).json()["items"]
    assert sum(s["detail"].casefold() == "are nicotine vaping liquids allowed?" for s in signals) == 1
    told = (await http.get("/api/v1/notifications", headers=headers("p-sam"))).json()["items"]
    assert any(n["title"] == "A possible gap was reported" for n in told)
    assert (await http.post("/api/v1/workspaces/ws-ae/gap-signals", json={"question": ""}, headers=headers("p-alex"))).status_code == 422
