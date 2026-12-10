from functools import cache
from urllib.parse import quote

from django.conf import settings
from storages.backends.s3 import S3Storage


@cache
def public_storage() -> S3Storage:
    """Storage that signs URLs for the endpoint the browser can reach."""
    return S3Storage(endpoint_url=settings.S3_PUBLIC_ENDPOINT_URL)


def presigned_url(name: str, filename: str | None = None) -> str:
    params = {}
    if filename:
        # RFC 6266/5987: ASCII fallback plus UTF-8 name (umlauts in German file names).
        ascii_name = filename.encode("ascii", "ignore").decode().replace('"', "").replace("\\", "") or "download"
        params["ResponseContentDisposition"] = (
            f"attachment; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(filename, safe='')}"
        )
    return public_storage().url(name, parameters=params or None)
