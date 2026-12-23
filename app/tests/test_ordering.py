from app.models import Blog, Testimonial, Topic, db


def test_testimonials_keep_order_after_edit(admin_client):
    for name in "ABC":
        db.session.add(Testimonial(first_name=name, last_name="Z", stars=5, body="b"))
        db.session.commit()
    assert admin_client.put("/api/testimonial/1/edit", data={"favorited": "true"}).status_code == 200
    listed = admin_client.get("/api/testimonial/").json["testimonials"]
    assert [t["first_name"] for t in listed] == ["A", "B", "C"]


def test_topic_blogs_keep_order_after_edit(admin_client):
    topic = Topic(topic="T", color="#000000")
    db.session.add(topic)
    for title in "ABC":
        db.session.add(Blog(title=title, body="b", thumbnail="/images/x.png", topics=topic))
        db.session.commit()
    data = {"title": "A", "body": "new", "topic_id": topic.id}
    assert admin_client.put("/api/blogs/1/edit", data=data).status_code == 200
    db.session.expire_all()
    listed = admin_client.get(f"/api/topics/{topic.id}").json["blogs"]
    assert [b["title"] for b in listed] == ["A", "B", "C"]
