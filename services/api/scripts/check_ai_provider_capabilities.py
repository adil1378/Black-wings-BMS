from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib import error as url_error
from urllib import request as url_request

from app.core.config import get_settings
from app.routers.v1.ai import _provider_payload, _provider_url
from app.services.ai_studio_providers import _endpoint_url, _extract_media_asset


TIMEOUT_SECONDS = 30


@dataclass
class ProbeResult:
    name: str
    status: str
    http_status: int | None = None
    response_keys: list[str] | None = None
    usable_media_url: bool | None = None
    binary_response: bool = False
    reason: str = ""


def _present(value: Any) -> bool:
    return bool(str(value or "").strip())


def _secret_present(value: Any) -> bool:
    return value is not None and bool(value.get_secret_value().strip())


def _safe_reason(value: Any) -> str:
    text = str(value or "").replace("\r", " ").replace("\n", " ").strip()
    return text[:180]


def _read_json_response(response: Any) -> tuple[dict[str, Any] | None, bool]:
    content_type = str(response.headers.get("Content-Type", "")).lower()
    body = response.read()
    if "application/json" not in content_type:
        return None, bool(body)
    try:
        parsed = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, bool(body)
    return parsed if isinstance(parsed, dict) else {"response": parsed}, False


def _post_json(endpoint: str, api_key: str, payload: dict[str, Any]) -> tuple[int, dict[str, Any] | None, bool, str]:
    request = url_request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with url_request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310 - developer diagnostic script.
            parsed, binary = _read_json_response(response)
            return int(response.status), parsed, binary, ""
    except url_error.HTTPError as exc:
        parsed, _binary = _read_json_response(exc)
        reason = ""
        if isinstance(parsed, dict):
            error_body = parsed.get("error")
            if isinstance(error_body, dict):
                reason = _safe_reason(error_body.get("message") or error_body.get("type"))
            else:
                reason = _safe_reason(parsed.get("message") or parsed.get("detail"))
        return int(exc.code), parsed, False, reason or _safe_reason(exc.reason)
    except (url_error.URLError, TimeoutError, OSError) as exc:
        return 0, None, False, _safe_reason(exc)


def _shape_keys(body: dict[str, Any] | None) -> list[str]:
    if not isinstance(body, dict):
        return []
    return sorted(str(key) for key in body.keys())


def _media_url_found(body: dict[str, Any] | None, provider_name: str) -> bool:
    if not isinstance(body, dict):
        return False
    return _extract_media_asset(body, provider_name) is not None


def _print_config() -> None:
    settings = get_settings()
    print("Safe config summary")
    print(f"OPENAI_BASE_URL present: {_present(settings.openai_base_url)}")
    print(f"OPENAI_API_KEY present: {_secret_present(settings.openai_api_key)}")
    print(f"OPENAI_MODEL: {settings.openai_model}")
    print(f"OPENAI_WIRE_API: {settings.openai_wire_api}")
    print(f"OPENAI_IMAGE_ENDPOINT_PATH: {settings.openai_image_endpoint_path}")
    print(f"OPENAI_VOICE_ENDPOINT_PATH: {settings.openai_voice_endpoint_path}")
    print(f"OPENAI_VIDEO_ENDPOINT_PATH: {settings.openai_video_endpoint_path}")
    print(f"OPENAI_IMAGE_MODEL: {settings.openai_image_model or '(not set)'}")
    print(f"OPENAI_VOICE_MODEL: {settings.openai_voice_model or '(not set)'}")
    print(f"OPENAI_VIDEO_MODEL: {settings.openai_video_model or '(not set)'}")


def _print_result(result: ProbeResult) -> None:
    print(f"{result.name}: {result.status}")
    if result.http_status is not None:
        print(f"  http_status: {result.http_status}")
    if result.response_keys is not None:
        print(f"  response_shape_keys: {', '.join(result.response_keys) or '(none)'}")
    if result.usable_media_url is not None:
        print(f"  usable_media_url: {result.usable_media_url}")
    if result.binary_response:
        print("  binary_response: true")
    if result.reason:
        print(f"  reason: {result.reason}")


def check_text() -> ProbeResult:
    settings = get_settings()
    if settings.openai_api_key is None or not _present(settings.openai_base_url):
        return ProbeResult("Text", "skipped", reason="OPENAI_API_KEY or OPENAI_BASE_URL missing")
    wire_api = settings.openai_wire_api.strip().lower().replace("-", "_")
    payload = _provider_payload(
        model=settings.openai_model,
        system_prompt="Reply with one short sentence.",
        user_message="Say hello from Black Wings.",
        wire_api=wire_api,
    )
    http_status, body, binary, reason = _post_json(
        _provider_url(settings.openai_base_url, wire_api),
        settings.openai_api_key.get_secret_value(),
        payload,
    )
    status = "working" if 200 <= http_status < 300 else "failed"
    return ProbeResult("Text", status, http_status, _shape_keys(body), None, binary, reason)


def check_image() -> ProbeResult:
    settings = get_settings()
    if settings.openai_api_key is None or not _present(settings.openai_base_url):
        return ProbeResult("Image", "skipped", reason="OPENAI_API_KEY or OPENAI_BASE_URL missing")
    payload = {
        "model": (settings.openai_image_model or settings.openai_model).strip(),
        "prompt": "Simple product poster for a local food shop.",
        "media_type": "image",
    }
    http_status, body, binary, reason = _post_json(
        _endpoint_url(settings.openai_base_url, settings.openai_image_endpoint_path),
        settings.openai_api_key.get_secret_value(),
        payload,
    )
    usable = _media_url_found(body, "Image Generator")
    status = "working" if 200 <= http_status < 300 and usable else "failed"
    return ProbeResult("Image", status, http_status, _shape_keys(body), usable, binary, reason)


def check_voice() -> ProbeResult:
    settings = get_settings()
    if settings.openai_api_key is None or not _present(settings.openai_base_url):
        return ProbeResult("Voice", "skipped", reason="OPENAI_API_KEY or OPENAI_BASE_URL missing")
    payload = {
        "model": (settings.openai_voice_model or settings.openai_model).strip(),
        "input": "Fresh chicken available today. Order now.",
        "script": "Fresh chicken available today. Order now.",
        "media_type": "voice",
    }
    http_status, body, binary, reason = _post_json(
        _endpoint_url(settings.openai_base_url, settings.openai_voice_endpoint_path),
        settings.openai_api_key.get_secret_value(),
        payload,
    )
    usable = _media_url_found(body, "Voice Generator")
    status = "working" if 200 <= http_status < 300 and (usable or binary) else "failed"
    return ProbeResult("Voice", status, http_status, _shape_keys(body), usable, binary, reason)


def check_video() -> ProbeResult:
    settings = get_settings()
    if settings.openai_api_key is None or not _present(settings.openai_base_url):
        return ProbeResult("Video", "skipped", reason="OPENAI_API_KEY or OPENAI_BASE_URL missing")
    if not _present(settings.openai_video_model):
        return ProbeResult("Video", "skipped", reason="OPENAI_VIDEO_MODEL not set")
    payload = {
        "model": settings.openai_video_model.strip(),
        "prompt": "Create a short local business promo video.",
        "media_type": "video",
    }
    http_status, body, binary, reason = _post_json(
        _endpoint_url(settings.openai_base_url, settings.openai_video_endpoint_path),
        settings.openai_api_key.get_secret_value(),
        payload,
    )
    usable = _media_url_found(body, "Video Generator")
    status = "working" if 200 <= http_status < 300 and usable else "failed"
    return ProbeResult("Video", status, http_status, _shape_keys(body), usable, binary, reason)


def main() -> None:
    _print_config()
    print("")
    for result in (check_text(), check_image(), check_voice(), check_video()):
        _print_result(result)


if __name__ == "__main__":
    main()
