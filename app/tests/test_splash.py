def test_splash_order_is_stable_after_edit(admin_client):
    ids = []
    for title in ["one", "two", "three"]:
        data = {"title": title, "header": "h", "paragraph": "p"}
        ids.append(admin_client.post("/api/splash/create", data=data).json["id"])
    edited = {"title": "one", "header": "new", "paragraph": "p"}
    assert admin_client.put(f"/api/splash/{ids[0]}", data=edited).status_code == 200

    listed = admin_client.get("/api/splash/").json["paragraphs"]
    assert [p["title"] for p in listed] == ["one", "two", "three"]
