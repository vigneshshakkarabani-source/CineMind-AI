def test_body_limit(client):
    assert client.post("/chat",content=b"a"*65537).status_code==413


def test_quota(client):
    settings = client.app.state.config
    settings.requests_per_minute = 1
    try:
        assert client.get("/health").status_code==200
        assert client.get("/health").status_code==429
    finally:
        settings.requests_per_minute = 0

