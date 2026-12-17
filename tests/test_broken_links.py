from conftest import MockApi

from ohdear import OhDear


async def test_broken_links_all(api: MockApi, ohdear: OhDear):
    api.get(
        "/broken-links/123",
        json={
            "data": [
                {
                    "crawled_url": "https://example.com/broken",
                    "status_code": 404,
                    "found_on_url": "https://example.com",
                }
            ]
        },
    )
    broken_links = await ohdear.broken_links.all(123)

    assert type(broken_links) is list
    assert type(broken_links[0]) == dict
    assert type(broken_links[0].get("crawled_url")) == str
    assert type(broken_links[0].get("status_code")) == int
    assert type(broken_links[0].get("found_on_url")) == str
