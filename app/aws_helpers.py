"""Image storage in any S3-compatible service.

Files are private in the bucket. Aurora serves them itself from /media, so
saved addresses keep working whatever hostname the site is using.
"""
import os
import uuid
from functools import lru_cache

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from flask import current_app

MEDIA_PREFIX = "/media/"
# The extension decides the content type. What the uploader claims is ignored.
CONTENT_TYPES = {
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "gif": "image/gif",
}
ALLOWED_EXTENSIONS = set(CONTENT_TYPES)
STORAGE_ERRORS = (BotoCoreError, ClientError)


@lru_cache(maxsize=1)
def s3_client():
    return boto3.client(
        "s3",
        aws_access_key_id=os.environ.get("S3_KEY"),
        aws_secret_access_key=os.environ.get("S3_SECRET"),
        endpoint_url=os.environ.get("S3_ENDPOINT_URL") or None,
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
        config=Config(
            connect_timeout=3,
            read_timeout=10,
            retries={"total_max_attempts": 2},
            s3={"addressing_style": "path"},
        ),
    )


def bucket_name():
    return os.environ.get("S3_BUCKET", "")


def extension(filename):
    return filename.rsplit(".", 1)[-1].lower()


def upload_file_to_s3(file):
    """Store an image. Returns {"url": ...}, or {"errors": ...} if storage fails."""
    ext = extension(file.filename)
    key = f"{uuid.uuid4().hex}.{ext}"
    try:
        s3_client().put_object(
            Bucket=bucket_name(),
            Key=key,
            Body=file.stream,
            ContentType=CONTENT_TYPES[ext],
        )
    except STORAGE_ERRORS + (ValueError,) as error:
        current_app.logger.error("Image upload failed: %s", error)
        return {"errors": "The image could not be saved. Please try again."}
    return {"url": f"{MEDIA_PREFIX}{key}"}


def remove_file_from_s3(url):
    """Delete an uploaded image. Starter images ship with the app and are kept."""
    if not url or not url.startswith(MEDIA_PREFIX):
        return
    try:
        s3_client().delete_object(Bucket=bucket_name(), Key=url[len(MEDIA_PREFIX):])
    except STORAGE_ERRORS as error:
        # An unused file is harmless, so it should not block the admin.
        current_app.logger.warning("Could not delete %s: %s", url, error)
