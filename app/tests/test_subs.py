import pytest

NOT_CONFIGURED = {"errors": "Mailchimp is not configured"}


@pytest.fixture(autouse=True)
def no_mailchimp_key(monkeypatch):
    monkeypatch.delenv("MC_KEY", raising=False)


def test_subscribers_not_configured(admin_client):
    r = admin_client.get("/api/subs/")
    assert r.status_code == 503
    assert r.json == NOT_CONFIGURED


def test_delete_subscriber_not_configured(admin_client):
    r = admin_client.delete("/api/subs/abc/delete")
    assert r.status_code == 503
    assert r.json == NOT_CONFIGURED
