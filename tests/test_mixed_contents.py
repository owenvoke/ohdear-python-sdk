import requests_mock

from ohdear import OhDear

ohdear = OhDear("abcdefghijklmnopqrstuvwxyz123457890")


def test_mixed_content_all():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/mixed-content/123",
            json={
                "data": [
                    {
                        "element_name": "img",
                        "mixed_content_url": "http://example.com/image.jpg",
                        "found_on_url": "https://example.com",
                    }
                ]
            },
        )
        mixed_content = ohdear.mixed_content.all(123)

        assert type(mixed_content) is list
        assert type(mixed_content[0]) is dict
        assert mixed_content[0].get("element_name") == "img"
        assert (
            mixed_content[0].get("mixed_content_url") == "http://example.com/image.jpg"
        )
        assert mixed_content[0].get("found_on_url") == "https://example.com"
