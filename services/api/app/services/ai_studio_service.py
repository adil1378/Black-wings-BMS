"""Application service for AI Studio generation."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from app.services.ai_studio_prompting import AiStudioPromptInput, build_ai_studio_prompt
from app.services.ai_studio_providers import (
    AiStudioProviderResult,
    detect_generation_type,
    generate_image_output,
    generate_text_output,
    generate_video_output,
    generate_voice_output,
    image_action_requires_source,
    new_generation_id,
    normalize_image_action,
    normalize_video_action,
    normalize_voice_action,
)


TextGenerator = Callable[..., Awaitable[str]]


@dataclass(frozen=True)
class AiStudioPlan:
    detected_intent: str
    selected_engine: str
    selected_action: str | None
    output_type: str
    requires_source_image: bool
    missing_inputs: list[str]
    should_call_provider: bool
    fallback_reason: str | None
    confidence: float
    campaign_mode: bool


@dataclass(frozen=True)
class AiStudioGenerationInput:
    action: str | None
    action_details: str | None
    audience_context: str | None
    brand_style: str | None
    business_tone: str | None
    business_type: str | None
    campaign_mode: bool
    command: str
    content_type: str | None
    extra_details: str | None
    generation_type: str | None
    image_action: str | None
    voice_action: str | None
    video_action: str | None
    image_style: str | None
    aspect_ratio: str | None
    text_to_include: str | None
    background: str | None
    lighting: str | None
    camera_look: str | None
    negative_instructions: str | None
    source_image_provided: bool
    source_image_name: str | None
    replacement_background: str | None
    industry: str | None
    language: str | None
    location: str | None
    offer_details: str | None
    platform: str | None
    previous_output: str | None
    product_context: str | None
    product_or_service: str | None
    promotion_goal: str | None
    target_customers: str | None
    template: str | None
    tone: str | None
    words_to_avoid: str | None
    words_to_use: str | None
    workspace_name: str | None


@dataclass(frozen=True)
class AiStudioGenerationResult:
    id: str
    generation_type: str
    status: str
    media_status: str | None
    media_type: str | None
    media_url: str | None
    preview_url: str | None
    download_url: str | None
    media_prompt: str | None
    negative_prompt: str | None
    image_action: str | None
    image_style: str | None
    aspect_ratio: str | None
    text_to_include: str | None
    layout_notes: str | None
    generation_metadata: dict
    provider_status: str | None
    provider_name: str | None
    created_at: str | None
    generation_time: float | None
    content_type: str
    language: str
    generated_text: str | None
    output_file_url: str | None
    output_preview_url: str | None
    prompt_used: str | None
    script: str | None
    storyboard: str | None
    scenes: list[str]
    voiceover: str | None
    on_screen_text: list[str]
    suggestions: list[str]
    missing_details: list[str]
    safety_note: str | None
    provider_message: str | None
    estimated_wait_message: str | None
    asset_id: str | None


IMAGE_ROUTE_KEYWORDS = (
    "image",
    "poster",
    "banner",
    "flyer",
    "logo",
    "thumbnail",
    "photo",
    "picture",
    "photoshoot",
    "design",
    "creative",
    "instagram post image",
    "instagram story",
    "whatsapp status",
    "youtube thumbnail",
    "remove background",
    "edit image",
    "upscale",
    "variation",
    "image prompt",
    "negative prompt",
    "aspect ratio",
)
VOICE_ROUTE_KEYWORDS = (
    "voice",
    "voiceover",
    "audio",
    "voice ad",
    "audio message",
    "announcement",
    "shop announcement",
    "whatsapp audio",
    "product promo voice",
    "reel voiceover",
    "youtube short voiceover",
)
VIDEO_ROUTE_KEYWORDS = (
    "video",
    "reel",
    "youtube short",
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
CAMPAIGN_ROUTE_KEYWORDS = ("campaign", "campaign pack")


def _normalized_command(input_data: AiStudioGenerationInput) -> str:
    return " ".join(
        f"{input_data.command} {input_data.content_type or ''} {input_data.template or ''} {input_data.previous_output or ''}".lower().split(),
    )


def _contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    return any(keyword in text for keyword in keywords)


def plan_ai_studio_generation(input_data: AiStudioGenerationInput) -> AiStudioPlan:
    command_text = _normalized_command(input_data)
    requested_type = (input_data.generation_type or "auto").strip().lower()
    campaign_mode = input_data.campaign_mode or _contains_any(command_text, CAMPAIGN_ROUTE_KEYWORDS)

    if requested_type == "image":
        output_type = "image"
        selected_engine = "image"
        confidence = 1.0
    elif requested_type == "voice":
        output_type = "voice"
        selected_engine = "voice"
        confidence = 1.0
    elif requested_type == "video":
        output_type = "video"
        selected_engine = "video"
        confidence = 1.0
    elif _contains_any(command_text, VOICE_ROUTE_KEYWORDS):
        output_type = "voice"
        selected_engine = "voice"
        confidence = 0.92
    elif _contains_any(command_text, VIDEO_ROUTE_KEYWORDS):
        output_type = "video"
        selected_engine = "video"
        confidence = 0.92
    elif _contains_any(command_text, IMAGE_ROUTE_KEYWORDS):
        output_type = "image"
        selected_engine = "design" if any(word in command_text for word in ("poster", "banner", "flyer", "logo", "thumbnail", "design")) else "image"
        confidence = 0.92
    elif campaign_mode:
        output_type = "text"
        selected_engine = "campaign"
        confidence = 0.88
    else:
        output_type = detect_generation_type(input_data.command, input_data.generation_type)
        selected_engine = "content" if output_type == "text" else output_type
        confidence = 0.72 if requested_type == "auto" else 1.0

    selected_action = None
    if output_type == "image":
        selected_action = normalize_image_action(
            input_data.image_action,
            command=input_data.command,
            content_type=input_data.content_type,
        )
    if output_type == "voice":
        selected_action = normalize_voice_action(
            input_data.voice_action,
            command=input_data.command,
            content_type=input_data.content_type,
        )
    if output_type == "video":
        selected_action = normalize_video_action(
            input_data.video_action,
            command=input_data.command,
            content_type=input_data.content_type,
        )

    missing_inputs: list[str] = []
    fallback_reason = None
    requires_source_image = bool(selected_action and image_action_requires_source(selected_action))
    if requires_source_image and not input_data.source_image_provided:
        missing_inputs.append("source_image")
        fallback_reason = "missing_source_image"
    if selected_action == "replace_background" and not (
        input_data.replacement_background or input_data.background or ""
    ).strip():
        missing_inputs.append("replacement_background")
        fallback_reason = "missing_replacement_background"

    return AiStudioPlan(
        detected_intent=selected_action or selected_engine,
        selected_engine=selected_engine,
        selected_action=selected_action,
        output_type=output_type,
        requires_source_image=requires_source_image,
        missing_inputs=missing_inputs,
        should_call_provider=not missing_inputs,
        fallback_reason=fallback_reason,
        confidence=confidence,
        campaign_mode=campaign_mode,
    )


def missing_details_for(input_data: AiStudioGenerationInput, plan: AiStudioPlan | None = None) -> list[str]:
    missing: list[str] = []
    if not (input_data.product_or_service or "").strip():
        missing.append("product_or_service")
    if not (input_data.target_customers or "").strip():
        missing.append("target_customers")
    if not (input_data.platform or "").strip():
        missing.append("platform")
    routing_plan = plan or plan_ai_studio_generation(input_data)
    for item in routing_plan.missing_inputs:
        if item not in missing:
            missing.append(item)
    return missing


async def generate_ai_studio_content(
    input_data: AiStudioGenerationInput,
    *,
    text_generator: TextGenerator,
) -> AiStudioGenerationResult:
    plan = plan_ai_studio_generation(input_data)
    generation_type = plan.output_type
    prompt = build_ai_studio_prompt(
        AiStudioPromptInput(
            action=input_data.action,
            action_details=input_data.action_details,
            audience_context=input_data.audience_context,
            brand_style=input_data.brand_style,
            business_tone=input_data.business_tone,
            business_type=input_data.business_type,
            campaign_mode=plan.campaign_mode,
            command=input_data.command,
            content_type=input_data.content_type,
            extra_details=input_data.extra_details,
            generation_type=generation_type,
            image_action=plan.selected_action or input_data.image_action,
            voice_action=plan.selected_action if generation_type == "voice" else input_data.voice_action,
            video_action=plan.selected_action if generation_type == "video" else input_data.video_action,
            image_style=input_data.image_style,
            aspect_ratio=input_data.aspect_ratio,
            text_to_include=input_data.text_to_include,
            background=input_data.background,
            lighting=input_data.lighting,
            camera_look=input_data.camera_look,
            negative_instructions=input_data.negative_instructions,
            source_image_provided=input_data.source_image_provided,
            source_image_name=input_data.source_image_name,
            replacement_background=input_data.replacement_background,
            industry=input_data.industry,
            language=input_data.language,
            location=input_data.location,
            offer_details=input_data.offer_details,
            platform=input_data.platform,
            previous_output=input_data.previous_output,
            product_context=input_data.product_context,
            product_or_service=input_data.product_or_service,
            promotion_goal=input_data.promotion_goal,
            target_customers=input_data.target_customers,
            template=input_data.template,
            tone=input_data.tone,
            words_to_avoid=input_data.words_to_avoid,
            words_to_use=input_data.words_to_use,
            workspace_name=input_data.workspace_name,
        ),
    )
    user_message = input_data.command.strip() or (
        f"Apply this action to the previous output: {input_data.action or 'Improve'}"
    )
    provider_result: AiStudioProviderResult
    if generation_type == "image":
        provider_result = await generate_image_output(
            aspect_ratio=input_data.aspect_ratio,
            background=input_data.background,
            camera_look=input_data.camera_look,
            image_action=plan.selected_action or input_data.image_action,
            image_style=input_data.image_style,
            lighting=input_data.lighting,
            negative_instructions=input_data.negative_instructions,
            replacement_background=input_data.replacement_background,
            source_image_provided=input_data.source_image_provided,
            text_to_include=input_data.text_to_include,
            system_prompt=prompt,
            user_message=user_message,
            text_generator=text_generator,
        )
    elif generation_type == "voice":
        provider_result = await generate_voice_output(
            voice_action=plan.selected_action or input_data.voice_action,
            system_prompt=prompt,
            user_message=user_message,
            text_generator=text_generator,
        )
    elif generation_type == "video":
        provider_result = await generate_video_output(
            video_action=plan.selected_action or input_data.video_action,
            system_prompt=prompt,
            user_message=user_message,
            text_generator=text_generator,
        )
    else:
        provider_result = await generate_text_output(
            system_prompt=prompt,
            user_message=user_message,
            text_generator=text_generator,
        )

    missing_details = missing_details_for(input_data, plan)
    generation_metadata = {
        **provider_result.generation_metadata,
        "planner": {
            "confidence": plan.confidence,
            "detected_intent": plan.detected_intent,
            "fallback_reason": plan.fallback_reason,
            "missing_inputs": plan.missing_inputs,
            "output_type": plan.output_type,
            "requires_source_image": plan.requires_source_image,
            "selected_action": plan.selected_action,
            "selected_engine": plan.selected_engine,
            "should_call_provider": plan.should_call_provider,
        },
    }
    suggestions = [
        "Add product or service details for a more specific output.",
        "Add target customers and platform for better wording.",
    ][: 2 if missing_details else 1]
    return AiStudioGenerationResult(
        id=new_generation_id(),
        generation_type=provider_result.generation_type,
        status=provider_result.status,
        media_status=provider_result.media_status,
        media_type=provider_result.media_type,
        media_url=provider_result.media_url,
        preview_url=provider_result.preview_url,
        download_url=provider_result.download_url,
        media_prompt=provider_result.media_prompt,
        negative_prompt=provider_result.negative_prompt,
        image_action=provider_result.image_action,
        image_style=provider_result.image_style,
        aspect_ratio=provider_result.aspect_ratio,
        text_to_include=provider_result.text_to_include,
        layout_notes=provider_result.layout_notes,
        generation_metadata=generation_metadata,
        provider_status=provider_result.provider_status,
        provider_name=provider_result.provider_name,
        created_at=provider_result.created_at,
        generation_time=provider_result.generation_time,
        content_type=(input_data.content_type or "Auto Detect").strip() or "Auto Detect",
        language=(input_data.language or "English").strip() or "English",
        generated_text=provider_result.generated_text,
        output_file_url=provider_result.output_file_url,
        output_preview_url=provider_result.output_preview_url,
        prompt_used=provider_result.prompt_used,
        script=provider_result.script,
        storyboard=provider_result.storyboard,
        scenes=provider_result.scenes,
        voiceover=provider_result.voiceover,
        on_screen_text=provider_result.on_screen_text,
        suggestions=suggestions,
        missing_details=missing_details,
        safety_note="No fake discounts, prices, guarantees, or reviews were added unless provided.",
        provider_message=provider_result.provider_message,
        estimated_wait_message=provider_result.estimated_wait_message,
        asset_id=provider_result.asset_id,
    )
