import re

from botocore.exceptions import ClientError
from flask import Blueprint, Response, current_app

from app.aws_helpers import (
    ALLOWED_EXTENSIONS,
    CONTENT_TYPES,
    STORAGE_ERRORS,
    bucket_name,
    extension,
    s3_client,
)

media_routes = Blueprint("media", __name__)
KEY = re.compile(rf"[0-9a-f]{{32}}\.({'|'.join(sorted(ALLOWED_EXTENSIONS))})")


@media_routes.route("/<key>")
def get_media(key):
    """
    Get an uploaded image
    """
    if not KEY.fullmatch(key):
        return {"errors": "Image not found"}, 404
    try:
        image = s3_client().get_object(Bucket=bucket_name(), Key=key)
    except STORAGE_ERRORS as error:
        if isinstance(error, ClientError) and error.response["Error"]["Code"] == "NoSuchKey":
            return {"errors": "Image not found"}, 404
        current_app.logger.error("Could not read %s: %s", key, error)
        return {"errors": "Image storage is unavailable"}, 502
    response = Response(
        image["Body"].iter_chunks(64 * 1024), content_type=CONTENT_TYPES[extension(key)]
    )
    response.content_length = image["ContentLength"]
    # Names are never reused, so browsers can keep images
    response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response
