"""Provider adapters and intent detection for AI Studio."""

import asyncio
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from time import perf_counter
from typing import Any, Protocol
from urllib import error as url_error
from urllib import request as url_request
from uuid import uuid4

from app.core.config import get_settings

GenerationType = str
IMAGE_ACTIONS = {
    "generate_image",
    "image_to_image",
    "edit_image",
    "remove_background",
    "replace_background",
    "upscale_image",
    "create_variations",
    "logo_concept",
    "poster_design",
    "packaging_design",
    "product_photoshoot",
    "ai_photoshoot",
    "social_media_creative",
    "food_ad",
    "product_ad",
    "banner_design",
    "whatsapp_status_image",
    "instagram_post",
    "instagram_story",
    "youtube_thumbnail",
    "website_hero_image",
}
VOICE_ACTIONS = {
    "text_to_speech",
    "voiceover_script",
    "ad_voice",
    "whatsapp_audio",
    "product_promo_voice",
    "shop_announcement",
    "food_ad_voice",
    "business_intro_voice",
    "reel_voiceover",
    "youtube_short_voiceover",
    "customer_message_voice",
    "offer_announcement",
    "premium_voice",
    "local_friendly_voice",
    "professional_voice",
}
VIDEO_ACTIONS = {
    "text_to_video",
    "product_ad_video",
    "instagram_reel",
    "youtube_short",
    "facebook_video",
    "whatsapp_status_video",
    "food_promo_video",
    "business_intro_video",
    "festival_offer_video",
    "product_showcase_video",
    "explainer_video",
    "cinematic_ad",
    "storyboard",
    "scene_plan",
    "shot_list",
    "video_script",
    "voiceover_video",
    "cta_video",
}
SOURCE_IMAGE_ACTIONS = {
    "image_to_image",
    "edit_image",
    "remove_background",
    "replace_background",
    "upscale_image",
}


@dataclass(frozen=True)
class AiStudioMediaAsset:
    media_url: str
    preview_url: str | None = None
    download_url: str | None = None
    asset_id: str | None = None
    provider_name: str | None = None


@dataclass(frozen=True)
class AiStudioProviderResult:
    generation_type: GenerationType
    status: str
    media_status: str | None = None
    media_type: str | None = None
    media_url: str | None = None
    preview_url: str | None = None
    download_url: str | None = None
    media_prompt: str | None = None
    negative_prompt: str | None = None
    image_action: str | None = None
    image_style: str | None = None
    aspect_ratio: str | None = None
    text_to_include: str | None = None
    layout_notes: str | None = None
    generation_metadata: dict[str, Any] = field(default_factory=dict)
    provider_status: str | None = None
    generated_text: str | None = None
    output_file_url: str | None = None
    output_preview_url: str | None = None
    prompt_used: str | None = None
    script: str | None = None
    storyboard: str | None = None
    scenes: list[str] = field(default_factory=list)
    voiceover: str | None = None
    on_screen_text: list[str] = field(default_factory=list)
    provider_message: str | None = None
    estimated_wait_message: str | None = None
    asset_id: str | None = None
    provider_name: str | None = None
    created_at: str | None = None
    generation_time: float | None = None


class ImageProvider(Protocol):
    provider_name: str

    async def generate_image(self, *, prompt: str) -> AiStudioMediaAsset:
        """Generate an image and return a real media URL."""


class VoiceProvider(Protocol):
    provider_name: str

    async def generate_voice(self, *, script: str) -> AiStudioMediaAsset:
        """Generate audio and return a real media URL."""


class VideoProvider(Protocol):
    provider_name: str

    async def generate_video(self, *, storyboard: str) -> AiStudioMediaAsset:
        """Generate a video and return a real media URL."""


IMAGE_KEYWORDS = (
    "image",
    "poster image",
    "photo",
    "picture",
    "visual",
    "logo",
    "banner design",
    "photoshoot",
)
VOICE_KEYWORDS = (
    "voice",
    "voiceover",
    "audio",
    "audio message",
    "voice ad",
    "announcement",
    "shop announcement",
    "whatsapp audio",
    "product promo voice",
)
VIDEO_KEYWORDS = (
    "video",
    "reel",
    "youtube short",
    "short script",
    "30 second",
    "video ad",
    "instagram reel",
    "facebook video",
    "whatsapp status video",
    "restaurant promo",
    "food promo",
    "product showcase",
    "explainer video",
    "cinematic ad",
    "storyboard",
    "scene plan",
    "shot list",
)


def normalize_image_action(value: str | None, *, command: str = "", content_type: str | None = None) -> str:
    cleaned = (value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if cleaned in IMAGE_ACTIONS:
        return cleaned
    haystack = f"{command} {content_type or ''}".lower()
    if "remove background" in haystack or "background removal" in haystack:
        return "remove_background"
    if "replace background" in haystack or "change background" in haystack:
        return "replace_background"
    if "upscale" in haystack or "increase quality" in haystack:
        return "upscale_image"
    if "variation" in haystack:
        return "create_variations"
    if "image to image" in haystack:
        return "image_to_image"
    if "edit image" in haystack:
        return "edit_image"
    if "logo" in haystack:
        return "logo_concept"
    if "packaging" in haystack:
        return "packaging_design"
    if "photoshoot" in haystack:
        return "product_photoshoot"
    if "food ad" in haystack or "food advertisement" in haystack:
        return "food_ad"
    if "product ad" in haystack or "product advertisement" in haystack:
        return "product_ad"
    if "whatsapp status" in haystack:
        return "whatsapp_status_image"
    if "instagram story" in haystack:
        return "instagram_story"
    if "instagram post" in haystack:
        return "instagram_post"
    if "youtube thumbnail" in haystack:
        return "youtube_thumbnail"
    if "website hero" in haystack:
        return "website_hero_image"
    if "banner" in haystack:
        return "banner_design"
    if "poster" in haystack:
        return "poster_design"
    if "social" in haystack or "creative" in haystack:
        return "social_media_creative"
    return "generate_image"


def image_action_requires_source(action: str) -> bool:
    return action in SOURCE_IMAGE_ACTIONS


def normalize_voice_action(value: str | None, *, command: str = "", content_type: str | None = None) -> str:
    cleaned = (value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if cleaned in VOICE_ACTIONS:
        return cleaned
    haystack = f"{command} {content_type or ''}".lower()
    if "whatsapp" in haystack and "audio" in haystack:
        return "whatsapp_audio"
    if "restaurant" in haystack or "food ad" in haystack or "food advertisement" in haystack:
        return "food_ad_voice"
    if "shop announcement" in haystack or "announcement" in haystack:
        return "shop_announcement"
    if "business intro" in haystack or "introduce my business" in haystack:
        return "business_intro_voice"
    if "reel" in haystack:
        return "reel_voiceover"
    if "youtube short" in haystack:
        return "youtube_short_voiceover"
    if "customer" in haystack:
        return "customer_message_voice"
    if "offer" in haystack:
        return "offer_announcement"
    if "premium" in haystack:
        return "premium_voice"
    if "local" in haystack or "friendly" in haystack:
        return "local_friendly_voice"
    if "professional" in haystack:
        return "professional_voice"
    if "product promo" in haystack or "product promotion" in haystack:
        return "product_promo_voice"
    if "ad" in haystack or "advertisement" in haystack:
        return "ad_voice"
    if "text to speech" in haystack or "tts" in haystack:
        return "text_to_speech"
    return "voiceover_script"


def normalize_video_action(value: str | None, *, command: str = "", content_type: str | None = None) -> str:
    cleaned = (value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if cleaned in VIDEO_ACTIONS:
        return cleaned
    haystack = f"{command} {content_type or ''}".lower()
    if "reel" in haystack:
        return "instagram_reel"
    if "youtube short" in haystack or "shorts" in haystack:
        return "youtube_short"
    if "facebook" in haystack and "video" in haystack:
        return "facebook_video"
    if "whatsapp" in haystack and "status" in haystack:
        return "whatsapp_status_video"
    if "restaurant" in haystack or "food promo" in haystack or "food ad" in haystack:
        return "food_promo_video"
    if "business intro" in haystack or "introduce my business" in haystack:
        return "business_intro_video"
    if "festival" in haystack or "eid" in haystack or "diwali" in haystack:
        return "festival_offer_video"
    if "storyboard" in haystack:
        return "storyboard"
    if "scene plan" in haystack or "scene planner" in haystack:
        return "scene_plan"
    if "shot list" in haystack:
        return "shot_list"
    if "video script" in haystack:
        return "video_script"
    if "product showcase" in haystack or "showcase" in haystack:
        return "product_showcase_video"
    if "product ad" in haystack or "product promo" in haystack:
        return "product_ad_video"
    if "explainer" in haystack:
        return "explainer_video"
    if "cinematic" in haystack:
        return "cinematic_ad"
    if "voiceover" in haystack or "on-screen text" in haystack or "on screen text" in haystack:
        return "voiceover_video"
    if "cta" in haystack or "ending" in haystack:
        return "cta_video"
    return "text_to_video"


def normalize_generation_type(value: str | None) -> GenerationType:
    cleaned = (value or "auto").strip().lower()
    if cleaned in {"text", "image", "voice", "video"}:
        return cleaned
    return "auto"


def detect_generation_type(command: str, requested_type: str | None) -> GenerationType:
    normalized = " ".join(command.lower().split())
    requested = normalize_generation_type(requested_type)
    if requested != "auto":
        return requested
    if any(keyword in normalized for keyword in VOICE_KEYWORDS):
        return "voice"
    if any(keyword in normalized for keyword in VIDEO_KEYWORDS):
        return "video"
    if any(keyword in normalized for keyword in IMAGE_KEYWORDS):
        return "image"
    return "text"


def image_provider_configured() -> bool:
    return resolve_image_provider() is not None


def voice_provider_configured() -> bool:
    return resolve_voice_provider() is not None


def video_provider_configured() -> bool:
    return resolve_video_provider() is not None


def media_generator_unavailable_message(media_kind: str) -> str:
    if media_kind == "image":
        return "Media generator is not connected yet. Use this prompt with an image tool."
    if media_kind == "voice":
        return "Media generator is not connected yet. Use this script with a voice tool."
    return "Media generator is not connected yet. Use this prompt/script with an image, video, or voice tool."


def media_generation_failed_message() -> str:
    return "Media could not be generated right now."


def upload_needed_message() -> str:
    return "Please upload an image for this action."


def image_model_not_configured_message() -> str:
    return "Image model is not configured."


def voice_model_not_configured_message() -> str:
    return "Voice model is not configured."


def video_model_not_configured_message() -> str:
    return "Video model is not configured."


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _clean_url(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    cleaned = value.strip()
    if not cleaned:
        return None
    if cleaned.startswith(("http://", "https://")):
        return cleaned
    return None


def _endpoint_url(base_url: str, endpoint_path: str) -> str:
    normalized_base = base_url.rstrip("/")
    normalized_path = endpoint_path.strip() or "/"
    if normalized_path.startswith(("http://", "https://")):
        return normalized_path
    return f"{normalized_base}/{normalized_path.lstrip('/')}"


def _extract_media_asset(body: dict[str, Any], provider_name: str) -> AiStudioMediaAsset | None:
    media_url = (
        _clean_url(body.get("media_url"))
        or _clean_url(body.get("url"))
        or _clean_url(body.get("image_url"))
        or _clean_url(body.get("audio_url"))
        or _clean_url(body.get("output_url"))
    )
    if not media_url:
        data = body.get("data")
        if isinstance(data, dict):
            media_url = (
                _clean_url(data.get("media_url"))
                or _clean_url(data.get("url"))
                or _clean_url(data.get("image_url"))
                or _clean_url(data.get("audio_url"))
                or _clean_url(data.get("output_url"))
            )
        elif isinstance(data, list) and data and isinstance(data[0], dict):
            first = data[0]
            media_url = (
                _clean_url(first.get("media_url"))
                or _clean_url(first.get("url"))
                or _clean_url(first.get("image_url"))
                or _clean_url(first.get("audio_url"))
                or _clean_url(first.get("output_url"))
            )
    if not media_url:
        output = body.get("output")
        if isinstance(output, str):
            media_url = _clean_url(output)
        elif isinstance(output, list):
            for item in output:
                if isinstance(item, str):
                    media_url = _clean_url(item)
                elif isinstance(item, dict):
                    media_url = (
                        _clean_url(item.get("media_url"))
                        or _clean_url(item.get("url"))
                        or _clean_url(item.get("image_url"))
                        or _clean_url(item.get("audio_url"))
                        or _clean_url(item.get("output_url"))
                    )
                if media_url:
                    break
    if not media_url:
        return None
    return AiStudioMediaAsset(
        media_url=media_url,
        preview_url=_clean_url(body.get("preview_url")) or media_url,
        download_url=_clean_url(body.get("download_url")) or media_url,
        asset_id=str(body.get("asset_id") or body.get("id") or "") or None,
        provider_name=str(body.get("provider_name") or provider_name),
    )


def _extract_async_video_asset(body: dict[str, Any], provider_name: str) -> AiStudioMediaAsset | None:
    status_value = str(body.get("status") or body.get("media_status") or "").lower()
    job_id = body.get("job_id") or body.get("asset_id") or body.get("id") or body.get("task_id")
    if status_value not in {"queued", "processing", "pending", "in_progress"} and not job_id:
        return None
    return AiStudioMediaAsset(
        media_url="",
        preview_url=None,
        download_url=None,
        asset_id=str(job_id or "") or None,
        provider_name=str(body.get("provider_name") or provider_name),
    )


class ConfiguredHttpImageProvider:
    def __init__(self, *, endpoint: str, api_key: str, provider_name: str, model: str = "") -> None:
        self.endpoint = endpoint
        self.api_key = api_key
        self.provider_name = provider_name
        self.model = model

    async def generate_image(self, *, prompt: str) -> AiStudioMediaAsset:
        return await _post_media_request(
            endpoint=self.endpoint,
            api_key=self.api_key,
            payload={"model": self.model, "prompt": prompt, "media_type": "image"},
            provider_name=self.provider_name,
        )


class ConfiguredHttpVoiceProvider:
    def __init__(self, *, endpoint: str, api_key: str, provider_name: str, model: str = "") -> None:
        self.endpoint = endpoint
        self.api_key = api_key
        self.provider_name = provider_name
        self.model = model

    async def generate_voice(self, *, script: str) -> AiStudioMediaAsset:
        return await _post_media_request(
            endpoint=self.endpoint,
            api_key=self.api_key,
            payload={"model": self.model, "input": script, "script": script, "media_type": "voice"},
            provider_name=self.provider_name,
        )


class UnifiedAIImageProvider(ConfiguredHttpImageProvider):
    pass


class UnifiedAIVoiceProvider(ConfiguredHttpVoiceProvider):
    pass


class UnifiedAIVideoProvider:
    def __init__(self, *, endpoint: str, api_key: str, model: str, provider_name: str) -> None:
        self.endpoint = endpoint
        self.api_key = api_key
        self.model = model
        self.provider_name = provider_name

    async def generate_video(self, *, storyboard: str) -> AiStudioMediaAsset:
        return await _post_media_request(
            endpoint=self.endpoint,
            api_key=self.api_key,
            payload={"model": self.model, "prompt": storyboard, "media_type": "video"},
            provider_name=self.provider_name,
        )


async def _post_media_request(
    *,
    endpoint: str,
    api_key: str,
    payload: dict[str, Any],
    provider_name: str,
) -> AiStudioMediaAsset:
    def _request() -> AiStudioMediaAsset:
        request = url_request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "Black-Wings-API/1.0",
            },
        )
        try:
            with url_request.urlopen(request, timeout=90) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (url_error.HTTPError, url_error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError("media provider request failed") from exc

        if not isinstance(body, dict):
            raise RuntimeError("media provider returned invalid response")
        asset = _extract_media_asset(body, provider_name)
        if asset is None:
            asset = _extract_async_video_asset(body, provider_name)
        if asset is None:
            raise RuntimeError("media provider did not return a media URL")
        return asset

    return await asyncio.to_thread(_request)


def resolve_image_provider() -> ImageProvider | None:
    settings = get_settings()
    image_model = settings.openai_image_model.strip()
    if not image_model:
        return None
    central_api_key = settings.openai_api_key
    if central_api_key is not None:
        return UnifiedAIImageProvider(
            endpoint=_endpoint_url(settings.openai_base_url, settings.openai_image_endpoint_path),
            api_key=central_api_key.get_secret_value(),
            model=image_model,
            provider_name="Unified AI Image Generator",
        )

    endpoint = settings.ai_studio_image_provider_url.strip()
    api_key = settings.ai_studio_image_provider_api_key
    if not endpoint or api_key is None:
        return None
    return ConfiguredHttpImageProvider(
        endpoint=endpoint,
        api_key=api_key.get_secret_value(),
        model=image_model,
        provider_name=settings.ai_studio_image_provider_name.strip() or "Image Generator",
    )


def resolve_voice_provider() -> VoiceProvider | None:
    settings = get_settings()
    voice_model = settings.openai_voice_model.strip()
    if not voice_model:
        return None
    central_api_key = settings.openai_api_key
    if central_api_key is not None:
        return UnifiedAIVoiceProvider(
            endpoint=_endpoint_url(settings.openai_base_url, settings.openai_voice_endpoint_path),
            api_key=central_api_key.get_secret_value(),
            model=voice_model,
            provider_name="Unified AI Voice Generator",
        )

    endpoint = settings.ai_studio_voice_provider_url.strip()
    api_key = settings.ai_studio_voice_provider_api_key
    if not endpoint or api_key is None:
        return None
    return ConfiguredHttpVoiceProvider(
        endpoint=endpoint,
        api_key=api_key.get_secret_value(),
        model=voice_model,
        provider_name=settings.ai_studio_voice_provider_name.strip() or "Voice Generator",
    )


def resolve_video_provider() -> VideoProvider | None:
    settings = get_settings()
    central_api_key = settings.openai_api_key
    video_model = (settings.openai_video_model or "").strip()
    if central_api_key is None or not video_model:
        return None
    return UnifiedAIVideoProvider(
        endpoint=_endpoint_url(settings.openai_base_url, settings.openai_video_endpoint_path),
        api_key=central_api_key.get_secret_value(),
        model=video_model,
        provider_name="Unified AI Video Generator",
    )


async def generate_text_output(
    *,
    system_prompt: str,
    user_message: str,
    text_generator,
) -> AiStudioProviderResult:
    generated_text = await text_generator(
        system_prompt=system_prompt,
        user_message=user_message,
    )
    return AiStudioProviderResult(
        generation_type="text",
        status="completed",
        media_status="completed",
        media_type="text",
        provider_status="ready",
        generated_text=generated_text,
    )


async def generate_image_output(
    *,
    aspect_ratio: str | None = None,
    background: str | None = None,
    camera_look: str | None = None,
    image_action: str | None = None,
    image_style: str | None = None,
    lighting: str | None = None,
    negative_instructions: str | None = None,
    replacement_background: str | None = None,
    source_image_provided: bool = False,
    text_to_include: str | None = None,
    system_prompt: str,
    user_message: str,
    text_generator,
) -> AiStudioProviderResult:
    normalized_action = normalize_image_action(image_action, command=user_message)
    negative_prompt = (negative_instructions or "No fake prices, no fake discounts, no fake reviews, no misleading claims, no clutter.").strip()
    selected_aspect_ratio = (aspect_ratio or "Auto").strip() or "Auto"
    selected_style = (image_style or "Auto").strip() or "Auto"
    layout_notes = "; ".join(
        part
        for part in [
            f"Background: {background.strip()}" if background and background.strip() else "",
            f"Lighting: {lighting.strip()}" if lighting and lighting.strip() else "",
            f"Camera/look: {camera_look.strip()}" if camera_look and camera_look.strip() else "",
        ]
        if part
    ) or "Use a clean, premium, local-business-ready composition."
    generation_metadata = {
        "action": normalized_action,
        "aspect_ratio": selected_aspect_ratio,
        "fallback_reason": None,
        "style": selected_style,
        "source_image_provided": source_image_provided,
    }
    if image_action_requires_source(normalized_action) and not source_image_provided:
        message = upload_needed_message()
        return AiStudioProviderResult(
            generation_type="image",
            status="needs_input",
            media_status="needs_source_image",
            media_type="image",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=message,
            negative_prompt=negative_prompt,
            image_action=normalized_action,
            image_style=selected_style,
            aspect_ratio=selected_aspect_ratio,
            text_to_include=(text_to_include or "").strip() or None,
            layout_notes=layout_notes,
            generation_metadata={**generation_metadata, "fallback_reason": "missing_source_image"},
            provider_status="not_ready",
            generated_text=message,
            prompt_used=message,
            provider_message=message,
        )
    if normalized_action == "replace_background" and not (replacement_background or background or "").strip():
        message = "Please add the replacement background details."
        return AiStudioProviderResult(
            generation_type="image",
            status="needs_input",
            media_status="needs_background_details",
            media_type="image",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=message,
            negative_prompt=negative_prompt,
            image_action=normalized_action,
            image_style=selected_style,
            aspect_ratio=selected_aspect_ratio,
            text_to_include=(text_to_include or "").strip() or None,
            layout_notes=layout_notes,
            generation_metadata={**generation_metadata, "fallback_reason": "missing_replacement_background"},
            provider_status="not_ready",
            generated_text=message,
            prompt_used=message,
            provider_message=message,
        )
    image_prompt = await text_generator(
        system_prompt=system_prompt,
        user_message=user_message,
    )
    provider = resolve_image_provider()
    if provider is None:
        settings = get_settings()
        image_model_configured = bool(settings.openai_image_model.strip())
        provider_message = (
            image_model_not_configured_message()
            if not image_model_configured
            else media_generator_unavailable_message("image")
        )
        fallback_reason = (
            "image_model_not_configured"
            if not image_model_configured
            else "provider_not_configured"
        )
        return AiStudioProviderResult(
            generation_type="image",
            status="provider_unavailable",
            media_status="prompt_ready",
            media_type="image",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=image_prompt,
            negative_prompt=negative_prompt,
            image_action=normalized_action,
            image_style=selected_style,
            aspect_ratio=selected_aspect_ratio,
            text_to_include=(text_to_include or "").strip() or None,
            layout_notes=layout_notes,
            generation_metadata={**generation_metadata, "fallback_reason": fallback_reason},
            provider_status="not_connected",
            generated_text=image_prompt,
            prompt_used=image_prompt,
            provider_message=provider_message,
        )
    started_at = perf_counter()
    try:
        asset = await provider.generate_image(prompt=image_prompt)
    except RuntimeError as exc:
        fallback_reason = (
            "no_usable_media_url"
            if "media URL" in str(exc)
            else "provider_failed"
        )
        return AiStudioProviderResult(
            generation_type="image",
            status="provider_unavailable",
            media_status="prompt_ready",
            media_type="image",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=image_prompt,
            negative_prompt=negative_prompt,
            image_action=normalized_action,
            image_style=selected_style,
            aspect_ratio=selected_aspect_ratio,
            text_to_include=(text_to_include or "").strip() or None,
            layout_notes=layout_notes,
            generation_metadata={**generation_metadata, "fallback_reason": fallback_reason},
            provider_status="failed",
            provider_name=provider.provider_name,
            generated_text=image_prompt,
            prompt_used=image_prompt,
            provider_message=media_generation_failed_message(),
        )
    generation_time = round(perf_counter() - started_at, 3)
    return AiStudioProviderResult(
        generation_type="image",
        status="completed",
        media_status="generated",
        media_type="image",
        media_url=asset.media_url,
        preview_url=asset.preview_url or asset.media_url,
        download_url=asset.download_url or asset.media_url,
        media_prompt=image_prompt,
        negative_prompt=negative_prompt,
        image_action=normalized_action,
        image_style=selected_style,
        aspect_ratio=selected_aspect_ratio,
        text_to_include=(text_to_include or "").strip() or None,
        layout_notes=layout_notes,
        generation_metadata=generation_metadata,
        provider_status="ready",
        provider_name=asset.provider_name or provider.provider_name,
        generated_text=image_prompt,
        output_file_url=asset.media_url,
        output_preview_url=asset.preview_url or asset.media_url,
        prompt_used=image_prompt,
        provider_message="Image generated.",
        asset_id=asset.asset_id,
        created_at=_utc_now(),
        generation_time=generation_time,
    )


async def generate_voice_output(
    *,
    voice_action: str | None = None,
    system_prompt: str,
    user_message: str,
    text_generator,
) -> AiStudioProviderResult:
    normalized_action = normalize_voice_action(voice_action, command=user_message)
    script = await text_generator(
        system_prompt=system_prompt,
        user_message=user_message,
    )
    provider = resolve_voice_provider()
    if provider is None:
        settings = get_settings()
        voice_model_configured = bool(settings.openai_voice_model.strip())
        provider_message = (
            voice_model_not_configured_message()
            if not voice_model_configured
            else media_generator_unavailable_message("voice")
        )
        fallback_reason = (
            "voice_model_not_configured"
            if not voice_model_configured
            else "provider_not_configured"
        )
        return AiStudioProviderResult(
            generation_type="voice",
            status="provider_unavailable",
            media_status="script_ready",
            media_type="voice",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=script,
            generation_metadata={"action": normalized_action, "fallback_reason": fallback_reason},
            provider_status="not_connected",
            generated_text=script,
            script=script,
            voiceover=script,
            provider_message=provider_message,
        )
    started_at = perf_counter()
    try:
        asset = await provider.generate_voice(script=script)
    except RuntimeError:
        return AiStudioProviderResult(
            generation_type="voice",
            status="provider_unavailable",
            media_status="script_ready",
            media_type="voice",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=script,
            generation_metadata={"action": normalized_action, "fallback_reason": "provider_failed"},
            provider_status="failed",
            provider_name=provider.provider_name,
            generated_text=script,
            script=script,
            voiceover=script,
            provider_message=media_generation_failed_message(),
        )
    generation_time = round(perf_counter() - started_at, 3)
    return AiStudioProviderResult(
        generation_type="voice",
        status="completed",
        media_status="generated",
        media_type="voice",
        media_url=asset.media_url,
        preview_url=asset.preview_url or asset.media_url,
        download_url=asset.download_url or asset.media_url,
        media_prompt=script,
        generation_metadata={"action": normalized_action, "fallback_reason": None},
        provider_status="ready",
        provider_name=asset.provider_name or provider.provider_name,
        generated_text=script,
        output_file_url=asset.media_url,
        output_preview_url=asset.preview_url or asset.media_url,
        script=script,
        voiceover=script,
        provider_message="Voice generated.",
        asset_id=asset.asset_id,
        created_at=_utc_now(),
        generation_time=generation_time,
    )


async def generate_video_output(
    *,
    video_action: str | None = None,
    system_prompt: str,
    user_message: str,
    text_generator,
) -> AiStudioProviderResult:
    normalized_action = normalize_video_action(video_action, command=user_message)
    storyboard = await text_generator(
        system_prompt=system_prompt,
        user_message=user_message,
    )
    provider = resolve_video_provider()
    if provider is None:
        settings = get_settings()
        video_model_configured = bool(settings.openai_video_model.strip())
        provider_message = (
            video_model_not_configured_message()
            if not video_model_configured
            else media_generator_unavailable_message("video")
        )
        fallback_reason = (
            "video_model_not_configured"
            if not video_model_configured
            else "provider_not_configured"
        )
        return AiStudioProviderResult(
            generation_type="video",
            status="provider_unavailable",
            media_status="storyboard_ready",
            media_type="video",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=storyboard,
            generation_metadata={"action": normalized_action, "fallback_reason": fallback_reason},
            provider_status="not_connected",
            generated_text=storyboard,
            storyboard=storyboard,
            script=storyboard,
            provider_message=provider_message,
            estimated_wait_message="Real video generation will show progress here when a media generator is connected.",
        )
    started_at = perf_counter()
    try:
        asset = await provider.generate_video(storyboard=storyboard)
    except RuntimeError:
        return AiStudioProviderResult(
            generation_type="video",
            status="provider_unavailable",
            media_status="storyboard_ready",
            media_type="video",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=storyboard,
            generation_metadata={"action": normalized_action, "fallback_reason": "provider_failed"},
            provider_status="failed",
            provider_name=provider.provider_name,
            generated_text=storyboard,
            storyboard=storyboard,
            script=storyboard,
            provider_message=media_generation_failed_message(),
            estimated_wait_message="Video is staying in storyboard mode until a real video URL is returned.",
        )
    generation_time = round(perf_counter() - started_at, 3)
    if not asset.media_url:
        return AiStudioProviderResult(
            generation_type="video",
            status="provider_unavailable",
            media_status="queued" if asset.asset_id else "processing",
            media_type="video",
            media_url=None,
            preview_url=None,
            download_url=None,
            media_prompt=storyboard,
            generation_metadata={
                "action": normalized_action,
                "fallback_reason": None,
                "job_id": asset.asset_id,
            },
            provider_status="processing",
            provider_name=asset.provider_name or provider.provider_name,
            generated_text=storyboard,
            storyboard=storyboard,
            script=storyboard,
            provider_message="Video generation has started.",
            estimated_wait_message="Video is processing. A preview will appear only after a real video URL is returned.",
            asset_id=asset.asset_id,
            created_at=_utc_now(),
            generation_time=generation_time,
        )
    return AiStudioProviderResult(
        generation_type="video",
        status="completed",
        media_status="generated",
        media_type="video",
        media_url=asset.media_url,
        preview_url=asset.preview_url or asset.media_url,
        download_url=asset.download_url or asset.media_url,
        media_prompt=storyboard,
        generation_metadata={"action": normalized_action, "fallback_reason": None},
        provider_status="ready",
        provider_name=asset.provider_name or provider.provider_name,
        generated_text=storyboard,
        output_file_url=asset.media_url,
        output_preview_url=asset.preview_url or asset.media_url,
        storyboard=storyboard,
        script=storyboard,
        provider_message="Video generated.",
        asset_id=asset.asset_id,
        created_at=_utc_now(),
        generation_time=generation_time,
    )


def new_generation_id() -> str:
    return str(uuid4())
