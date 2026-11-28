"""Details the foreign watch pages show: what people did with a notice's matches, sites, sources, coverage."""
import pytest

from .conftest import headers

pytestmark = pytest.mark.seeded


async def test_each_notice_says_whether_its_matches_still_need_a_person(http):
    notices = (await http.get("/api/v1/watch/notices", headers=headers("p-alex"))).json()["items"]
    matches = (await http.get("/api/v1/watch/matches?limit=200", headers=headers("p-alex"))).json()["items"]
    for n in notices:
        mine = [x for x in matches if x["notice_id"] == n["id"]]
        assert n["open_matches"] == sum(x["status"] == "open" for x in mine)
        assert (n["review_state"] == "review") == (n["open_matches"] > 0)
        assert (n["review_state"] == "no_match") == (not mine)
