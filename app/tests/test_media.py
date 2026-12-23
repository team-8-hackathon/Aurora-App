import base64
import io
import re

import boto3
import pytest
from moto import mock_s3

from app import aws_helpers
from app.models import Blog, Testimonial, Topic, db

PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


@pytest.fixture(autouse=True)
def s3_env(monkeypatch):
    monkeypatch.setenv("S3_BUCKET", "aurora-media")
    monkeypatch.setenv("S3_KEY", "test")
    monkeypatch.setenv("S3_SECRET", "test")
    monkeypatch.delenv("S3_ENDPOINT_URL", raising=False)
    aws_helpers.s3_client.cache_clear()
    yield
    aws_helpers.s3_client.cache_clear()


@pytest.fixture
def bucket():
    with mock_s3():
        s3 = boto3.client("s3", region_name="us-east-1", aws_access_key_id="test", aws_secret_access_key="test")
        s3.create_bucket(Bucket="aurora-media")
        yield s3


@pytest.fixture
def broken_s3(monkeypatch):
    monkeypatch.setenv("S3_ENDPOINT_URL", "http://127.0.0.1:1")


@pytest.fixture
def topic():
    topic = Topic(topic="Sleep", color="#000000")
    db.session.add(topic)
    db.session.commit()
    return topic


def post_blog(client, topic, filename="photo.png", content_type="image/png"):
    data = {
        "title": "Title",
        "body": "Body",
        "topic_id": topic.id,
        "thumbnail": (io.BytesIO(PNG_BYTES), filename, content_type),
    }
    return client.post("/api/blogs/create", data=data)


def test_upload_saves_relative_url(admin_client, bucket, topic):
    r = post_blog(admin_client, topic)
    assert r.status_code == 200
    assert re.fullmatch(r"/media/[0-9a-f]{32}\.png", r.json["thumbnail"])


def test_media_returns_image(admin_client, bucket, topic):
    # The uploader lies about the type. The extension decides.
    url = post_blog(admin_client, topic, content_type="text/html").json["thumbnail"]
    r = admin_client.get(url)
    assert r.status_code == 200
    assert r.data == PNG_BYTES
    assert r.content_type == "image/png"
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert "max-age=31536000" in r.headers["Cache-Control"]
    assert "Set-Cookie" not in r.headers


def test_missing_media_is_404(client, bucket):
    assert client.get("/media/" + "0" * 32 + ".png").status_code == 404


def test_media_only_serves_names_it_created(client, bucket):
    bucket.put_object(Bucket="aurora-media", Key="notes.html", Body=b"<script>")
    assert client.get("/media/notes.html").status_code == 404


def test_media_when_storage_is_down(client, broken_s3):
    assert client.get("/media/" + "0" * 32 + ".png").status_code == 502


@pytest.mark.parametrize("name", ["a.html", "a.svg", "a.pdf", "noextension"])
def test_non_images_rejected(admin_client, bucket, topic, name):
    assert post_blog(admin_client, topic, filename=name).status_code == 401
    assert Blog.query.count() == 0


def test_storage_down_saves_nothing(admin_client, topic, broken_s3):
    r = post_blog(admin_client, topic)
    assert r.status_code == 502
    assert "errors" in r.json
    assert Blog.query.count() == 0


def test_testimonial_storage_down_saves_nothing(client, broken_s3):
    data = {
        "first_name": "A", "last_name": "B", "stars": 5, "body": "Good",
        "profile_pic": (io.BytesIO(PNG_BYTES), "me.png"),
    }
    assert client.post("/api/testimonial/new", data=data).status_code == 502
    assert Testimonial.query.count() == 0


def test_deleting_blog_removes_its_image(admin_client, bucket, topic):
    blog = post_blog(admin_client, topic).json
    assert admin_client.delete(f"/api/blogs/{blog['id']}/delete").status_code == 200
    assert admin_client.get(blog["thumbnail"]).status_code == 404


def test_deleting_starter_blog_skips_storage(admin_client, topic, broken_s3):
    blog = Blog(title="T", body="B", thumbnail="/images/blog-images/ew1.png", topic_id=topic.id)
    db.session.add(blog)
    db.session.commit()
    assert admin_client.delete(f"/api/blogs/{blog.id}/delete").status_code == 200


def test_huge_upload_is_rejected(client, bucket):
    data = {
        "first_name": "A", "last_name": "B", "stars": 5, "body": "Good",
        "profile_pic": (io.BytesIO(b"x" * (11 * 1024 * 1024)), "me.png"),
    }
    r = client.post("/api/testimonial/new", data=data)
    assert r.status_code == 413
    assert r.json == {"errors": ["Images must be smaller than 10 MB."]}
    assert Testimonial.query.count() == 0


def stored(bucket):
    return bucket.list_objects_v2(Bucket="aurora-media").get("Contents", [])


def test_post_to_deleted_topic_is_rejected(admin_client, bucket, topic):
    data = {
        "title": "Title",
        "body": "Body",
        "topic_id": 999,
        "thumbnail": (io.BytesIO(PNG_BYTES), "photo.png", "image/png"),
    }
    r = admin_client.post("/api/blogs/create", data=data)
    assert r.status_code == 401
    assert r.json["errors"]["topic_id"] == ["That topic no longer exists."]
    assert stored(bucket) == []


def test_edit_to_deleted_topic_is_rejected(admin_client, bucket, topic):
    blog_id = post_blog(admin_client, topic).json["id"]
    data = {"title": "New", "body": "Body", "topic_id": 999}
    r = admin_client.put(f"/api/blogs/{blog_id}/edit", data=data)
    assert r.status_code == 401
    assert r.json["errors"]["topic_id"] == ["That topic no longer exists."]


@pytest.mark.parametrize("stars", [-1, 0, 6])
def test_star_rating_outside_range_is_rejected(client, bucket, stars):
    data = {
        "first_name": "Ana",
        "last_name": "Lee",
        "stars": stars,
        "body": "Good",
        "profile_pic": (io.BytesIO(PNG_BYTES), "me.png", "image/png"),
    }
    r = client.post("/api/testimonial/new", data=data)
    assert r.status_code == 401
    assert r.json["errors"]
    assert stored(bucket) == []
