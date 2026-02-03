from cartography.intel.nscale.client import NscaleClient, NscaleClientConfig


def test_collect_paginated_aggregates_pages(monkeypatch):
    config = NscaleClientConfig(base_url="https://example.com", token="token")
    client = NscaleClient(config)

    pages = [
        {"items": [{"id": 1}], "next": "abc"},
        {"items": [{"id": 2}], "next": None},
    ]

    def fake_get_json(path, params=None):
        if params and params.get("cursor") == "abc":
            return pages[1]
        return pages[0]

    monkeypatch.setattr(client, "get_json", fake_get_json)

    results = client.collect_paginated("/api/v1/resources")
    assert results == [{"id": 1}, {"id": 2}]


def test_collect_paginated_with_items_key(monkeypatch):
    config = NscaleClientConfig(base_url="https://example.com", token="token")
    client = NscaleClient(config)

    def fake_get_json(path, params=None):
        return [{"id": "a"}, {"id": "b"}]

    monkeypatch.setattr(client, "get_json", fake_get_json)

    results = client.collect_paginated("/api/v1/resources")
    assert results == [{"id": "a"}, {"id": "b"}]
