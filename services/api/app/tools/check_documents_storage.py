"""Safe diagnostics for Business Documents Supabase Storage configuration."""

from __future__ import annotations

from urllib import error as url_error
from urllib import request as url_request
from uuid import uuid4

from app.core.config import get_settings
from app.routers.v1.documents import DOCUMENT_BUCKET


def _bool(value: bool) -> str:
    return str(value).lower()


def _request(
    url: str,
    *,
    service_key: str,
    method: str = "GET",
    data: bytes | None = None,
    content_type: str | None = None,
) -> tuple[bool, int | None]:
    headers = {
        "Authorization": f"Bearer {service_key}",
        "apikey": service_key,
    }
    if content_type is not None:
        headers["Content-Type"] = content_type
    request = url_request.Request(
        url,
        data=data,
        method=method,
        headers=headers,
    )
    try:
        with url_request.urlopen(request, timeout=20):
            return True, None
    except url_error.HTTPError as exc:
        return False, exc.code
    except url_error.URLError:
        return False, None


def main() -> None:
    settings = get_settings()
    service_key = (
        settings.supabase_service_role_key.get_secret_value()
        if settings.supabase_service_role_key is not None
        else ""
    )
    supabase_url_configured = bool(settings.supabase_url.strip())
    service_role_key_configured = bool(service_key.strip())

    print(f"supabaseUrlConfigured={_bool(supabase_url_configured)}")
    print(f"serviceRoleKeyConfigured={_bool(service_role_key_configured)}")
    print(f"storageBucketName={DOCUMENT_BUCKET}")

    if not supabase_url_configured or not service_role_key_configured:
        print("storageClientCanListBuckets=false")
        print("businessDocumentsBucketExists=false")
        print("storageClientCanUploadSmallTestFile=false")
        print("storageClientCanDeleteSmallTestFile=false")
        return

    base_url = settings.supabase_url.rstrip("/")
    buckets_ok, _ = _request(
        f"{base_url}/storage/v1/bucket",
        service_key=service_key,
    )
    bucket_ok, _ = _request(
        f"{base_url}/storage/v1/bucket/{DOCUMENT_BUCKET}",
        service_key=service_key,
    )
    test_path = f"diagnostics/{uuid4()}.txt"
    upload_ok, _ = _request(
        f"{base_url}/storage/v1/object/{DOCUMENT_BUCKET}/{test_path}",
        service_key=service_key,
        method="POST",
        data=b"black-wings-storage-diagnostic",
        content_type="text/plain",
    )
    delete_ok = False
    if upload_ok:
        delete_ok, _ = _request(
            f"{base_url}/storage/v1/object/{DOCUMENT_BUCKET}/{test_path}",
            service_key=service_key,
            method="DELETE",
        )

    print(f"storageClientCanListBuckets={_bool(buckets_ok)}")
    print(f"businessDocumentsBucketExists={_bool(bucket_ok)}")
    print(f"storageClientCanUploadSmallTestFile={_bool(upload_ok)}")
    print(f"storageClientCanDeleteSmallTestFile={_bool(delete_ok)}")


if __name__ == "__main__":
    main()
