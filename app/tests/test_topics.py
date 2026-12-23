def test_create_topic_requires_login(client):
    r = client.post("/api/topics/create", data={"topic": "A", "color": "#000000"})
    assert r.status_code == 401


def test_topic_create_then_delete(admin_client):
    r = admin_client.post("/api/topics/create", data={"topic": "A", "color": "#000000"})
    assert r.status_code == 200
    topic_id = r.json["id"]
    assert admin_client.delete(f"/api/topics/{topic_id}/delete").status_code == 200
    assert admin_client.get(f"/api/topics/{topic_id}").status_code == 404
