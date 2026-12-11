import requests_mock

from ohdear import OhDear

ohdear = OhDear("abcdefghijklmnopqrstuvwxyz123457890")


def test_broken_links_all():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/broken-links/123",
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
        broken_links = ohdear.broken_links.all(123)

        assert type(broken_links) is list
        assert type(broken_links[0]) == dict
        assert type(broken_links[0].get("crawled_url")) == str
        assert type(broken_links[0].get("status_code")) == int
        assert type(broken_links[0].get("found_on_url")) == str
