import json
from uuid import uuid4

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.auth_context import AuthContext
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.main import app
from app.routers.v1 import ai as ai_router
from app.services import ai_studio_providers
from app.services.ai_studio_service import AiStudioGenerationInput, plan_ai_studio_generation


class FakeImageProvider:
    provider_name = "Test Image Generator"

    async def generate_image(self, *, prompt):
        return ai_studio_providers.AiStudioMediaAsset(
            media_url="https://media.example.com/image.png",
            preview_url="https://media.example.com/image-preview.png",
            download_url="https://media.example.com/image-download.png",
            asset_id="image-asset-1",
            provider_name=self.provider_name,
        )


class FailingImageProvider:
    provider_name = "Broken Image Generator"

    async def generate_image(self, *, prompt):
        raise RuntimeError("simulated image failure")


class RecordingImageProvider(FakeImageProvider):
    def __init__(self):
        self.prompts = []

    async def generate_image(self, *, prompt):
        self.prompts.append(prompt)
        return await super().generate_image(prompt=prompt)


class FakeVoiceProvider:
    provider_name = "Test Voice Generator"

    async def generate_voice(self, *, script):
        return ai_studio_providers.AiStudioMediaAsset(
            media_url="https://media.example.com/audio.mp3",
            preview_url="https://media.example.com/audio-preview.mp3",
            download_url="https://media.example.com/audio-download.mp3",
            asset_id="voice-asset-1",
            provider_name=self.provider_name,
        )


class FakeVideoProvider:
    provider_name = "Test Video Generator"

    async def generate_video(self, *, storyboard):
        return ai_studio_providers.AiStudioMediaAsset(
            media_url="https://media.example.com/video.mp4",
            preview_url="https://media.example.com/video-preview.mp4",
            download_url="https://media.example.com/video-download.mp4",
            asset_id="video-asset-1",
            provider_name=self.provider_name,
        )


class QueuedVideoProvider:
    provider_name = "Queued Video Generator"

    async def generate_video(self, *, storyboard):
        return ai_studio_providers.AiStudioMediaAsset(
            media_url="",
            asset_id="video-job-1",
            provider_name=self.provider_name,
        )


class FakeHttpResponse:
    def __init__(self, body: bytes):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return self.body


class FakeConnection:
    def __init__(self, fetchrow_results=None):
        self.fetchrow_results = list(fetchrow_results or [])
        self.calls = []

    async def fetchrow(self, query, *args):
        self.calls.append((query, args))
        if not self.fetchrow_results:
            return None
        return self.fetchrow_results.pop(0)


def studio_input_for_plan(
    command: str,
    *,
    generation_type: str | None = "auto",
    voice_action: str | None = None,
    previous_output: str | None = None,
) -> AiStudioGenerationInput:
    return AiStudioGenerationInput(
        action=None,
        action_details=None,
        audience_context=None,
        brand_style=None,
        business_tone=None,
        business_type=None,
        campaign_mode=False,
        command=command,
        content_type=None,
        extra_details=None,
        generation_type=generation_type,
        image_action=None,
        voice_action=voice_action,
        video_action=None,
        image_style=None,
        aspect_ratio=None,
        text_to_include=None,
        background=None,
        lighting=None,
        camera_look=None,
        negative_instructions=None,
        source_image_provided=False,
        source_image_name=None,
        replacement_background=None,
        industry=None,
        language=None,
        location=None,
        offer_details=None,
        platform=None,
        previous_output=previous_output,
        product_context=None,
        product_or_service=None,
        promotion_goal=None,
        target_customers=None,
        template=None,
        tone=None,
        words_to_avoid=None,
        words_to_use=None,
        workspace_name=None,
    )


def clear_overrides():
    app.dependency_overrides.clear()


def verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id):
    return [
        {"id": profile_id, "auth_user_id": auth_user_id},
        {
            "id": membership_id,
            "workspace_id": workspace_id,
            "user_profile_id": profile_id,
        },
    ]


def test_ai_studio_generate_requires_authentication():
    clear_overrides()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        json={"command": "Create a WhatsApp ad."},
    )

    assert response.status_code == 401


def test_ai_studio_generate_requires_command_or_previous_output():
    clear_overrides()
    auth_user_id = uuid4()

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return FakeConnection()

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        json={"command": "   "},
    )

    clear_overrides()
    assert response.status_code == 400
    assert response.json() == {"detail": "Command is required."}


def test_ai_studio_generate_returns_ready_content_and_prompt_rules():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    captured = {}
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return (
            "Subject: Business Supply Order\n\n"
            "Dear Arsalan,\n\n"
            "I would like to introduce Adils Products. We supply quality food products "
            "for local customers and business orders. You can place your order whenever "
            "you need fresh stock.\n\n"
            "Regards,\nAdils Products"
        )

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "command": (
                "mere liye ek application likho client ke liye client name hai "
                "arsalan mujhe in ko apne business ke bare me batana hai aur in ko "
                "bolna hai ke aap apna order de sakte hai"
            ),
            "content_type": "Auto Detect",
            "language": "English",
            "platform": "WhatsApp",
            "tone": "Professional",
        },
    )

    ai_router.call_ai_provider = original
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert "Dear Arsalan" in body["generated_text"]
    assert body["content_type"] == "Auto Detect"
    assert body["language"] == "English"
    assert body["safety_note"]
    assert "Detect the user’s intent" in captured["system_prompt"]
    assert "For application, proposal, or client message" in captured["system_prompt"]
    assert "Do not mention backend" in captured["system_prompt"]
    assert captured["user_message"].startswith("mere liye ek application")
    assert connection.calls[-1][1] == (workspace_id,)


def test_ai_studio_prompt_includes_templates_brand_voice_and_campaign_mode():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    captured = {}
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "WhatsApp message\nInstagram caption\nPoster text\nShort video script\nHeadlines\nCTA options"

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_voice_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_voice_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "brand_voice": {
                "brand_style": "Premium",
                "business_tone": "Trust-focused and direct",
                "words_to_avoid": "cheap, fake discount",
                "words_to_use": "fresh, reliable",
            },
            "campaign_mode": True,
            "command": "Create a campaign for fresh chicken supply for hotels.",
            "content_type": "Campaign Idea",
            "product_context": {
                "category": "Chicken",
                "description": "Fresh chicken for bulk orders",
                "name": "Fresh Chicken",
                "price": "not provided",
                "stock": "50",
            },
            "target_customers": "Hotels / Restaurants",
            "template": "Campaign Idea",
        },
    )

    ai_router.call_ai_provider = original
    ai_studio_providers.resolve_voice_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    prompt = captured["system_prompt"]
    assert "Template: Campaign Idea" in prompt
    assert "Campaign mode:" in prompt
    assert "Brand style: Premium" in prompt
    assert "Words to use: fresh, reliable" in prompt
    assert "Product context: Name: Fresh Chicken" in prompt


def test_ai_studio_campaign_command_selects_campaign_engine_without_toggle():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    captured = {}
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "Campaign pack: WhatsApp message, Instagram caption, poster text, video script, headlines, CTA options."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create a campaign for fresh chicken", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "text"
    assert "planner" not in body["generation_metadata"]
    assert "Campaign mode:" in captured["system_prompt"]


def test_ai_studio_auto_detects_image_and_returns_prompt_fallback():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Detailed image prompt: premium fresh chicken shop poster, warm lighting, clean layout."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create an image poster for fresh chicken shop", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "image"
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "prompt_ready"
    assert body["media_type"] == "image"
    assert body["provider_status"] == "not_connected"
    assert body["provider_message"] == "Media generator is not connected yet. Use this prompt with an image tool."
    assert body["generated_text"].startswith("Detailed image prompt")
    assert body["media_prompt"].startswith("Detailed image prompt")
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None
    assert body["output_file_url"] is None


def test_ai_studio_poster_command_routes_to_image_provider_path():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    image_provider = RecordingImageProvider()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Image prompt: premium chicken poster, clean layout, warm food lighting."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: image_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create a premium chicken poster", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "image"
    assert body["image_action"] == "poster_design"
    assert body["media_status"] == "generated"
    assert body["media_url"] == "https://media.example.com/image.png"
    assert image_provider.prompts == ["Image prompt: premium chicken poster, clean layout, warm food lighting."]
    assert "planner" not in body["generation_metadata"]
    assert body["generation_metadata"]["action"] == "poster_design"


def test_ai_studio_instagram_story_and_youtube_thumbnail_route_to_image_actions():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Image prompt: social creative."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: None
    client = TestClient(app)

    story_response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create Instagram story for fresh chicken", "generation_type": "auto"},
    )
    thumbnail_response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Make YouTube thumbnail for chicken supply", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert story_response.status_code == 200
    assert thumbnail_response.status_code == 200
    story_body = story_response.json()
    thumbnail_body = thumbnail_response.json()
    assert story_body["generation_type"] == "image"
    assert story_body["image_action"] == "instagram_story"
    assert thumbnail_body["generation_type"] == "image"
    assert thumbnail_body["image_action"] == "youtube_thumbnail"


def test_ai_studio_caption_command_selects_text_engine():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    captured = {}
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        captured.update(kwargs)
        return "Fresh chicken available today. Message us to order."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: (_ for _ in ()).throw(AssertionError("Image provider should not be used for captions."))
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Make an Instagram caption for fresh chicken", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "text"
    assert body["media_type"] == "text"
    assert body["generated_text"].startswith("Fresh chicken")
    assert captured["user_message"].startswith("Make an Instagram caption")


def test_ai_studio_voice_commands_select_voice_engine_and_actions():
    ad_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create a voice ad for fresh chicken"),
    )
    assert ad_plan.output_type == "voice"
    assert ad_plan.selected_engine == "voice"
    assert ad_plan.selected_action == "ad_voice"

    reel_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create 30 second reel voiceover for fresh chicken"),
    )
    assert reel_plan.output_type == "voice"
    assert reel_plan.selected_engine == "voice"
    assert reel_plan.selected_action == "reel_voiceover"

    whatsapp_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create WhatsApp audio message for today's offer"),
    )
    assert whatsapp_plan.output_type == "voice"
    assert whatsapp_plan.selected_engine == "voice"
    assert whatsapp_plan.selected_action == "whatsapp_audio"


def test_ai_studio_explicit_voice_action_is_respected():
    plan = plan_ai_studio_generation(
        studio_input_for_plan(
            "Make product promo voice",
            generation_type="voice",
            voice_action="professional_voice",
        ),
    )
    assert plan.output_type == "voice"
    assert plan.selected_engine == "voice"
    assert plan.selected_action == "professional_voice"


def test_ai_studio_caption_plan_does_not_route_to_voice():
    plan = plan_ai_studio_generation(
        studio_input_for_plan("Make an Instagram caption for fresh chicken"),
    )
    assert plan.output_type == "text"
    assert plan.selected_engine == "content"
    assert plan.selected_action != "voiceover_script"


def test_ai_studio_full_qa_routing_matrix():
    cases = [
        ("Create an Instagram caption for fresh chicken", "text", "content", None),
        ("Write WhatsApp offer message", "text", "content", None),
        ("Write email draft for hotel supply", "text", "content", None),
        ("Create a premium chicken poster", "image", "design", "poster_design"),
        ("Create Instagram story for fresh chicken", "image", "image", "instagram_story"),
        ("Make YouTube thumbnail for chicken supply", "image", "design", "youtube_thumbnail"),
        ("Remove background from this image", "image", "image", "remove_background"),
        ("Create a voice ad for fresh chicken", "voice", "voice", "ad_voice"),
        ("Create WhatsApp audio message", "voice", "voice", "whatsapp_audio"),
        ("Create 30 second voiceover", "voice", "voice", "voiceover_script"),
        ("Make shop announcement audio", "voice", "voice", "shop_announcement"),
        ("Create 30 second reel", "video", "video", "instagram_reel"),
        ("Make YouTube short", "video", "video", "youtube_short"),
        ("Create WhatsApp status video", "video", "video", "whatsapp_status_video"),
        ("Create storyboard for fresh chicken ad", "video", "video", "storyboard"),
        ("Create a full campaign for fresh chicken supply for hotels and restaurants", "text", "campaign", None),
    ]
    for command, output_type, selected_engine, selected_action in cases:
        plan = plan_ai_studio_generation(studio_input_for_plan(command))
        assert plan.output_type == output_type, command
        assert plan.selected_engine == selected_engine, command
        assert plan.selected_action == selected_action, command


def test_ai_studio_video_commands_select_video_engine_and_actions():
    ad_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create a video ad for fresh chicken"),
    )
    assert ad_plan.output_type == "video"
    assert ad_plan.selected_engine == "video"
    assert ad_plan.selected_action == "text_to_video"

    reel_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create 30 second reel for fresh chicken"),
    )
    assert reel_plan.output_type == "video"
    assert reel_plan.selected_engine == "video"
    assert reel_plan.selected_action == "instagram_reel"

    youtube_plan = plan_ai_studio_generation(
        studio_input_for_plan("Make YouTube short for fresh chicken"),
    )
    assert youtube_plan.output_type == "video"
    assert youtube_plan.selected_action == "youtube_short"

    whatsapp_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create WhatsApp status video for today's offer"),
    )
    assert whatsapp_plan.output_type == "video"
    assert whatsapp_plan.selected_action == "whatsapp_status_video"

    storyboard_plan = plan_ai_studio_generation(
        studio_input_for_plan("Create storyboard for my product ad"),
    )
    assert storyboard_plan.output_type == "video"
    assert storyboard_plan.selected_action == "storyboard"


def test_ai_studio_voiceover_command_still_selects_voice_engine():
    plan = plan_ai_studio_generation(
        studio_input_for_plan("Create 30 second voiceover for fresh chicken"),
    )
    assert plan.output_type == "voice"
    assert plan.selected_engine == "voice"
    assert plan.selected_action == "voiceover_script"


def test_ai_studio_previous_image_prompt_followup_stays_in_image_engine():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Image prompt: more premium food poster with polished lighting."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "command": "Make it premium",
            "generation_type": "auto",
            "previous_output": "Image prompt: fresh chicken poster. Negative prompt: clutter. Aspect ratio: 4:5.",
        },
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "image"
    assert body["status"] == "provider_unavailable"
    assert "planner" not in body["generation_metadata"]


def test_ai_studio_image_provider_success_returns_real_urls():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Detailed image prompt: premium fresh chicken shop poster."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: FakeImageProvider()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create an image poster for fresh chicken shop", "generation_type": "image"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["media_status"] == "generated"
    assert body["provider_status"] == "ready"
    assert body["provider_name"] is None
    assert body["media_url"] == "https://media.example.com/image.png"
    assert body["preview_url"] == "https://media.example.com/image-preview.png"
    assert body["download_url"] == "https://media.example.com/image-download.png"
    assert body["asset_id"] == "image-asset-1"
    assert body["output_file_url"] == body["media_url"]
    assert body["image_action"] == "poster_design"
    assert body["aspect_ratio"] == "Auto"


def test_ai_studio_image_prompt_fallback_returns_structured_image_fields():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Image prompt: premium fresh chicken poster with clear text."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "aspect_ratio": "4:5",
            "command": "Create a food ad for fresh chicken",
            "generation_type": "image",
            "image_action": "food_ad",
            "image_style": "Food Photography",
            "negative_instructions": "Avoid fake discount text.",
            "text_to_include": "Fresh Chicken",
        },
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "provider_unavailable"
    assert body["image_action"] == "food_ad"
    assert body["image_style"] == "Food Photography"
    assert body["aspect_ratio"] == "4:5"
    assert body["text_to_include"] == "Fresh Chicken"
    assert body["negative_prompt"] == "Avoid fake discount text."
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None


def test_ai_studio_image_to_image_without_source_image_needs_upload():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        raise AssertionError("Text provider should not be called when source image is missing.")

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "command": "Make this product photo premium",
            "generation_type": "image",
            "image_action": "image_to_image",
            "source_image_provided": False,
        },
    )

    ai_router.call_ai_provider = original_ai
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "needs_input"
    assert body["media_status"] == "needs_source_image"
    assert body["provider_message"] == "Please upload an image for this action."
    assert "source_image" in body["missing_details"]
    assert body["media_url"] is None


def test_ai_studio_background_replacement_missing_detail_needs_background():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        raise AssertionError("Text provider should not be called when replacement background is missing.")

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={
            "command": "Replace the background",
            "generation_type": "image",
            "image_action": "replace_background",
            "source_image_provided": True,
        },
    )

    ai_router.call_ai_provider = original_ai
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "needs_input"
    assert body["media_status"] == "needs_background_details"
    assert body["provider_message"] == "Please add the replacement background details."
    assert "replacement_background" in body["missing_details"]
    assert body["media_url"] is None


def test_ai_studio_invalid_provider_response_never_accepts_data_url():
    body = {"url": "data:image/png;base64,abc"}
    assert ai_studio_providers._extract_media_asset(body, "Test Provider") is None


def test_ai_studio_image_provider_requires_openai_image_model(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://central.example.com/")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4")
    monkeypatch.setenv("OPENAI_IMAGE_MODEL", "")

    provider = ai_studio_providers.resolve_image_provider()

    get_settings.cache_clear()
    assert provider is None


def test_ai_studio_missing_image_model_returns_clear_fallback(monkeypatch):
    clear_overrides()
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_IMAGE_MODEL", "")
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Image prompt: premium fresh chicken shop poster."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create an image poster for fresh chicken shop", "generation_type": "image"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    get_settings.cache_clear()
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "prompt_ready"
    assert body["provider_message"] == "Image model is not configured."
    assert body["generation_metadata"]["fallback_reason"] == "image_model_not_configured"
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None


def test_ai_studio_central_image_provider_uses_openai_base_url(monkeypatch):
    captured = {}
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://central.example.com/")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4")
    monkeypatch.setenv("OPENAI_IMAGE_MODEL", "gpt-image-2")

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeHttpResponse(
            json.dumps({"output": ["https://media.example.com/central-image.png"]}).encode("utf-8"),
        )

    monkeypatch.setattr(ai_studio_providers.url_request, "urlopen", fake_urlopen)
    provider = ai_studio_providers.resolve_image_provider()
    assert provider is not None

    import anyio

    async def run_provider():
        return await provider.generate_image(prompt="Premium poster")

    asset = anyio.run(run_provider)
    get_settings.cache_clear()
    assert captured["url"] == "https://central.example.com/v1/images/generations"
    assert captured["payload"]["model"] == "gpt-image-2"
    assert captured["payload"]["prompt"] == "Premium poster"
    assert asset.media_url == "https://media.example.com/central-image.png"


def test_ai_studio_image_provider_failure_returns_fallback_and_null_urls():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Detailed image prompt: premium fresh chicken shop poster."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_image_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_image_provider = lambda: FailingImageProvider()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create an image poster for fresh chicken shop", "generation_type": "image"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_image_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "prompt_ready"
    assert body["provider_status"] == "failed"
    assert body["provider_message"] == "Media could not be generated right now."
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None


def test_ai_studio_auto_detects_voice_and_returns_script_fallback(monkeypatch):
    clear_overrides()
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_VOICE_MODEL", "voice-model")
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Voiceover: Fresh chicken available today. Order now."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_voice_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_voice_provider = lambda: None
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create voiceover for fresh chicken ad", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original
    ai_studio_providers.resolve_voice_provider = original_resolver
    get_settings.cache_clear()
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "voice"
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "script_ready"
    assert body["media_type"] == "voice"
    assert body["provider_status"] == "not_connected"
    assert body["provider_message"] == "Media generator is not connected yet. Use this script with a voice tool."
    assert body["script"].startswith("Voiceover")
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None


def test_ai_studio_missing_voice_model_returns_clear_fallback(monkeypatch):
    clear_overrides()
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://central.example.com/")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4")
    monkeypatch.setenv("OPENAI_VOICE_MODEL", "")
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Voiceover: Fresh chicken available today. Order now."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create a voice ad for fresh chicken", "generation_type": "voice"},
    )

    ai_router.call_ai_provider = original
    get_settings.cache_clear()
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "voice"
    assert body["status"] == "provider_unavailable"
    assert body["provider_message"] == "Voice model is not configured."
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None
    assert body["generation_metadata"]["fallback_reason"] == "voice_model_not_configured"


def test_ai_studio_voice_provider_success_returns_real_audio_urls():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Voiceover: Fresh chicken available today. Order now."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_voice_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_voice_provider = lambda: FakeVoiceProvider()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create voiceover for fresh chicken ad", "generation_type": "voice"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_voice_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["media_status"] == "generated"
    assert body["provider_status"] == "ready"
    assert body["provider_name"] is None
    assert body["media_url"] == "https://media.example.com/audio.mp3"
    assert body["preview_url"] == "https://media.example.com/audio-preview.mp3"
    assert body["download_url"] == "https://media.example.com/audio-download.mp3"
    assert body["asset_id"] == "voice-asset-1"
    assert body["output_file_url"] == body["media_url"]


def test_ai_studio_central_voice_provider_uses_openai_base_url(monkeypatch):
    captured = {}
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://central.example.com/")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4")
    monkeypatch.setenv("OPENAI_VOICE_MODEL", "voice-model")

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeHttpResponse(
            json.dumps({"audio_url": "https://media.example.com/central-voice.mp3"}).encode("utf-8"),
        )

    monkeypatch.setattr(ai_studio_providers.url_request, "urlopen", fake_urlopen)
    provider = ai_studio_providers.resolve_voice_provider()
    assert provider is not None

    import anyio

    async def run_provider():
        return await provider.generate_voice(script="Fresh chicken available.")

    asset = anyio.run(run_provider)
    get_settings.cache_clear()
    assert captured["url"] == "https://central.example.com/v1/audio/speech"
    assert captured["payload"]["model"] == "voice-model"
    assert captured["payload"]["input"] == "Fresh chicken available."
    assert asset.media_url == "https://media.example.com/central-voice.mp3"


def test_ai_studio_voice_binary_response_without_storage_falls_back(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://central.example.com/")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4")
    monkeypatch.setenv("OPENAI_VOICE_MODEL", "voice-model")

    def fake_urlopen(request, timeout):
        return FakeHttpResponse(b"\x00\x01binary-audio")

    monkeypatch.setattr(ai_studio_providers.url_request, "urlopen", fake_urlopen)
    provider = ai_studio_providers.resolve_voice_provider()
    assert provider is not None

    import anyio

    async def run_provider():
        return await provider.generate_voice(script="Fresh chicken available.")

    try:
        anyio.run(run_provider)
    except RuntimeError as exc:
        assert "media provider request failed" in str(exc)
    else:
        raise AssertionError("Binary audio without storage should not return a fake URL.")
    get_settings.cache_clear()


def test_ai_studio_auto_detects_video_and_returns_storyboard_fallback():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "30 second storyboard: Scene 1 fresh chicken display. Scene 2 order CTA."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original = ai_router.call_ai_provider
    ai_router.call_ai_provider = fake_provider
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create 30 second reel video for fresh chicken", "generation_type": "auto"},
    )

    ai_router.call_ai_provider = original
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["generation_type"] == "video"
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "storyboard_ready"
    assert body["media_type"] == "video"
    assert body["provider_status"] == "not_connected"
    assert body["provider_message"] == "Video model is not configured."
    assert body["storyboard"].startswith("30 second storyboard")
    assert body["estimated_wait_message"]
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None
    assert body["generation_metadata"]["fallback_reason"] == "video_model_not_configured"


def test_ai_studio_video_provider_success_returns_real_video_urls():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(
                workspace_id,
                profile_id,
                auth_user_id,
                membership_id,
            ),
            {
                "name": "Adils Products",
                "business_type": "product",
                "industry": "Food supply",
                "team_size": "2-10",
                "location": "Aurangabad",
            },
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Video concept: premium fresh chicken ad. Scene 1 product. Scene 2 customer. CTA ending."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_video_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_video_provider = lambda: FakeVideoProvider()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create a video ad for fresh chicken", "generation_type": "video"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_video_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "completed"
    assert body["media_status"] == "generated"
    assert body["provider_status"] == "ready"
    assert body["provider_name"] is None
    assert body["media_url"] == "https://media.example.com/video.mp4"
    assert body["preview_url"] == "https://media.example.com/video-preview.mp4"
    assert body["download_url"] == "https://media.example.com/video-download.mp4"
    assert body["asset_id"] == "video-asset-1"
    assert body["output_file_url"] == body["media_url"]


def test_ai_studio_central_video_provider_async_job_has_no_fake_url(monkeypatch):
    captured = {}
    get_settings.cache_clear()
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://central.example.com/")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-5.4")
    monkeypatch.setenv("OPENAI_VIDEO_MODEL", "video-model")

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        return FakeHttpResponse(
            json.dumps({"status": "queued", "job_id": "video-job-1"}).encode("utf-8"),
        )

    monkeypatch.setattr(ai_studio_providers.url_request, "urlopen", fake_urlopen)
    provider = ai_studio_providers.resolve_video_provider()
    assert provider is not None

    import anyio

    async def run_provider():
        return await provider.generate_video(storyboard="Storyboard ready.")

    asset = anyio.run(run_provider)
    get_settings.cache_clear()
    assert captured["url"] == "https://central.example.com/v1/videos/generations"
    assert captured["payload"]["model"] == "video-model"
    assert captured["payload"]["prompt"] == "Storyboard ready."
    assert asset.media_url == ""
    assert asset.asset_id == "video-job-1"


def test_ai_studio_video_async_job_response_has_no_fake_url():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Storyboard: premium fresh chicken video."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_video_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_video_provider = lambda: QueuedVideoProvider()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create product ad video", "generation_type": "video"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_video_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "queued"
    assert body["provider_status"] == "processing"
    assert body["job_id"] == "video-job-1"
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None


def test_ai_studio_video_provider_invalid_response_returns_fallback():
    clear_overrides()
    auth_user_id = uuid4()
    profile_id = uuid4()
    workspace_id = uuid4()
    membership_id = uuid4()
    connection = FakeConnection(
        fetchrow_results=[
            *verified_context_connection(workspace_id, profile_id, auth_user_id, membership_id),
            {"name": "Adils Products", "business_type": "product", "industry": "Food supply", "team_size": "2-10", "location": "Aurangabad"},
        ],
    )

    class BrokenVideoProvider:
        provider_name = "Broken Video Generator"

        async def generate_video(self, *, storyboard):
            raise RuntimeError("media provider did not return a media URL")

    async def override_auth():
        return AuthContext(auth_user_id=auth_user_id)

    async def override_connection():
        return connection

    async def fake_provider(**kwargs):
        return "Storyboard: premium fresh chicken video."

    app.dependency_overrides[get_auth_context] = override_auth
    app.dependency_overrides[acquire_connection] = override_connection
    original_ai = ai_router.call_ai_provider
    original_resolver = ai_studio_providers.resolve_video_provider
    ai_router.call_ai_provider = fake_provider
    ai_studio_providers.resolve_video_provider = lambda: BrokenVideoProvider()
    client = TestClient(app)

    response = client.post(
        "/api/v1/ai/studio/generate",
        headers={"X-Workspace-Id": str(workspace_id)},
        json={"command": "Create product showcase video", "generation_type": "video"},
    )

    ai_router.call_ai_provider = original_ai
    ai_studio_providers.resolve_video_provider = original_resolver
    clear_overrides()
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "provider_unavailable"
    assert body["media_status"] == "storyboard_ready"
    assert body["provider_status"] == "failed"
    assert body["media_url"] is None
    assert body["preview_url"] is None
    assert body["download_url"] is None
