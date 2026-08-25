"""Workspace-scoped AI Business Brain routes."""

import asyncio
from datetime import datetime, timezone
import json
from urllib import error as url_error
from urllib import request as url_request
from uuid import UUID

import asyncpg
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core import errors
from app.core.auth_context import AuthContext
from app.core.config import get_settings
from app.core.database import acquire_connection
from app.dependencies.auth import get_auth_context
from app.dependencies.context import build_workspace_request_context
from app.routers.v1.context import get_workspace_id_header
from app.services.document_retrieval import (
    MAX_RETRIEVED_CHUNKS,
    RetrievedDocumentChunk,
    retrieve_relevant_document_chunks,
)
from app.services.ai_studio_service import (
    AiStudioGenerationInput,
    generate_ai_studio_content as run_ai_studio_generation,
)
from app.services.ai_brain_memory import (
    create_action_plan,
    expire_old_pending_plans_if_needed,
    get_action_plan,
    get_latest_pending_action_plan_for_conversation,
    mark_action_executed,
    mark_action_failed,
    mark_action_confirmed,
    record_action_history,
    update_action_plan_payload,
)
from app.services.ai_brain_business_memory import (
    get_current_preferences_summary,
    get_customer_count,
    get_low_stock_products,
    get_product_count,
    get_recent_ai_actions,
    get_today_ai_actions,
    get_today_payment_summary,
)
from app.services.ai_brain_planner import (
    action_preview_message,
    missing_details_message,
    is_ai_brain_confirmation_trigger,
    is_potential_action_follow_up,
    merge_follow_up_details,
    permission_denied_message,
    plan_ai_brain_action,
    plan_from_pending_payload,
    plan_ai_brain_read_intent,
    should_hold_product_for_more_details,
)
from app.services.ai_brain_tools import (
    AiBrainToolError,
    execute_add_customer,
    execute_add_payment,
    execute_add_product,
    execute_update_product_price,
    execute_update_product_stock,
    execute_update_customer_address,
    execute_update_customer_email,
    execute_update_customer_notes,
    execute_update_customer_phone,
)
from app.services.permissions import require_permission

router = APIRouter(prefix="/api/v1/ai", tags=["ai"])


async def _require_ai_permission(
    *,
    context,
    connection: asyncpg.Connection,
    key: str,
    action: str,
) -> None:
    await require_permission(
        connection=connection,
        workspace_id=context.workspace_membership.workspace_id,
        user_profile_id=context.user_profile.id,
        key=key,
        action=action,
    )


class AiBrainChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=120)


class AiBrainWorkspaceSummary(BaseModel):
    name: str
    business_type: str | None
    industry: str | None
    team_size: str | None
    location: str | None


class AiBrainDocumentSummary(BaseModel):
    title: str | None
    category: str
    file_name: str
    status: str


class AiBrainSource(BaseModel):
    document_id: UUID
    title: str
    file_name: str
    chunk_index: int


class AiBrainActionPreview(BaseModel):
    id: UUID
    action_type: str
    summary: str
    payload: dict
    missing_details: list[str]
    permission_key: str
    permission_action: str
    confirmation_level: str
    status: str
    expires_at: str


class AiBrainChatResponse(BaseModel):
    message: str
    conversation_id: str | None
    workspace: AiBrainWorkspaceSummary
    documents: list[AiBrainDocumentSummary]
    sources: list[AiBrainSource]
    capabilities: list[str]
    limitations: list[str]
    action_preview: AiBrainActionPreview | None = None


class AiBrainActionConfirmRequest(BaseModel):
    action_plan_id: UUID


class AiBrainActionConfirmResponse(BaseModel):
    message: str
    action_plan_id: UUID
    action_type: str
    status: str
    execution_enabled: bool = False


EXECUTABLE_AI_BRAIN_ACTIONS = {
    "add_product",
    "add_customer",
    "add_payment",
    "update_product_stock",
    "update_product_price",
    "update_customer_phone",
    "update_customer_email",
    "update_customer_address",
    "update_customer_notes",
}


class AiStudioBusinessContext(BaseModel):
    name: str | None = Field(default=None, max_length=200)
    business_type: str | None = Field(default=None, max_length=120)
    industry: str | None = Field(default=None, max_length=160)
    location: str | None = Field(default=None, max_length=160)


class AiStudioBrandVoice(BaseModel):
    brand_style: str | None = Field(default=None, max_length=120)
    business_tone: str | None = Field(default=None, max_length=240)
    words_to_use: str | None = Field(default=None, max_length=500)
    words_to_avoid: str | None = Field(default=None, max_length=500)


class AiStudioProductContext(BaseModel):
    name: str | None = Field(default=None, max_length=240)
    description: str | None = Field(default=None, max_length=800)
    price: str | None = Field(default=None, max_length=80)
    category: str | None = Field(default=None, max_length=240)
    stock: str | None = Field(default=None, max_length=80)


class AiStudioGenerateRequest(BaseModel):
    command: str = Field(default="", max_length=5000)
    action_details: str | None = Field(default=None, max_length=1000)
    audience_context: str | None = Field(default=None, max_length=240)
    brand_voice: AiStudioBrandVoice | None = None
    campaign_mode: bool = False
    content_type: str | None = Field(default=None, max_length=120)
    product_or_service: str | None = Field(default=None, max_length=240)
    product_context: AiStudioProductContext | None = None
    promotion_goal: str | None = Field(default=None, max_length=400)
    target_customers: str | None = Field(default=None, max_length=400)
    offer_details: str | None = Field(default=None, max_length=400)
    platform: str | None = Field(default=None, max_length=120)
    tone: str | None = Field(default=None, max_length=120)
    language: str | None = Field(default=None, max_length=80)
    extra_details: str | None = Field(default=None, max_length=1000)
    action: str | None = Field(default=None, max_length=240)
    previous_output: str | None = Field(default=None, max_length=6000)
    business_context: AiStudioBusinessContext | None = None
    generation_type: str | None = Field(default="auto", max_length=20)
    template: str | None = Field(default=None, max_length=160)
    image_action: str | None = Field(default=None, max_length=80)
    voice_action: str | None = Field(default=None, max_length=80)
    video_action: str | None = Field(default=None, max_length=80)
    image_style: str | None = Field(default=None, max_length=120)
    aspect_ratio: str | None = Field(default=None, max_length=40)
    text_to_include: str | None = Field(default=None, max_length=500)
    background: str | None = Field(default=None, max_length=500)
    lighting: str | None = Field(default=None, max_length=240)
    camera_look: str | None = Field(default=None, max_length=240)
    negative_instructions: str | None = Field(default=None, max_length=500)
    source_image_provided: bool = False
    source_image_name: str | None = Field(default=None, max_length=240)
    replacement_background: str | None = Field(default=None, max_length=500)


class AiStudioGenerateResponse(BaseModel):
    id: str | None = None
    generation_type: str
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
    job_id: str | None = None
    generation_metadata: dict = Field(default_factory=dict)
    provider_status: str | None = None
    provider_name: str | None = None
    created_at: str | None = None
    generation_time: float | None = None
    generated_text: str | None = None
    content_type: str
    language: str
    output_file_url: str | None = None
    output_preview_url: str | None = None
    prompt_used: str | None = None
    script: str | None = None
    storyboard: str | None = None
    scenes: list[str] = Field(default_factory=list)
    voiceover: str | None = None
    on_screen_text: list[str] = Field(default_factory=list)
    suggestions: list[str]
    missing_details: list[str]
    safety_note: str | None = None
    provider_message: str | None = None
    estimated_wait_message: str | None = None
    asset_id: str | None = None


def _row_value(row, key: str):
    try:
        return row[key]
    except KeyError:
        return None


_BROAD_BUSINESS_PATTERNS = (
    "tell me about my business",
    "what is my business",
    "summarize my company",
    "business overview",
    "about my company",
    "about my business",
)

_DEMO_SOURCE_MARKERS = ("demo", "test", "sample", "example")


def is_broad_business_question(message: str) -> bool:
    normalized = " ".join(message.lower().split())
    return any(pattern in normalized for pattern in _BROAD_BUSINESS_PATTERNS)


def is_demo_or_sample_source(chunk: RetrievedDocumentChunk) -> bool:
    source_text = f"{chunk.title} {chunk.file_name}".lower()
    return any(marker in source_text for marker in _DEMO_SOURCE_MARKERS)


def _format_chunk_context_line(chunk: RetrievedDocumentChunk) -> str:
    source_type = "Possible demo document" if is_demo_or_sample_source(chunk) else "Document"
    return f"[{source_type}: {chunk.title} ({chunk.file_name})]"


def _prompt_chunk_text(
    chunk: RetrievedDocumentChunk,
    *,
    broad_question: bool,
) -> str:
    content_limit = 700 if broad_question else 1600
    content = chunk.content_text[:content_limit].strip()
    if len(chunk.content_text) > content_limit:
        content = f"{content}..."
    return content


def build_ai_business_brain_prompt(
    *,
    workspace: AiBrainWorkspaceSummary,
    documents: list[AiBrainDocumentSummary],
    retrieved_chunks: list[RetrievedDocumentChunk],
    broad_question: bool,
) -> str:
    document_lines = [
        f"- {document.title or document.file_name} | {document.category} | {document.status}"
        for document in documents
    ]
    document_context = "\n".join(document_lines) if document_lines else "No uploaded document list is available yet."
    if retrieved_chunks:
        chunk_context = "\n\n".join(
            (
                f"{_format_chunk_context_line(chunk)}\n"
                f"{_prompt_chunk_text(chunk, broad_question=broad_question)}"
            )
            for chunk in retrieved_chunks
        )
        if broad_question:
            retrieval_rules = """- This is a broad business overview question. Start from the business profile.
- Use the document text below only as short supporting information when it clearly helps.
- Do not let uploaded files dominate the answer or override the business profile.
- If a file is marked as a possible demo document, gently say once: "Note: this looks like a demo document, so I’m treating it as sample business information."
- Mention sources only once at the end if you used document text.
- Do not repeat source names after every sentence or paragraph.
- Do not say you read unsupported PDF/DOCX file contents."""
        else:
            retrieval_rules = """- This is a specific question. Use the document text below when it directly answers the user.
- Answer directly first.
- Mention sources only once at the end if you used document text.
- If a file is marked as a possible demo document, gently say once: "Note: this looks like a demo document, so I’m treating it as sample business information."
- Do not say you read unsupported PDF/DOCX file contents."""
    else:
        chunk_context = "No matching uploaded TXT document text was found for this question."
        retrieval_rules = """- No matching uploaded TXT document text was found for this question.
- If the user asks about document contents, say simply: "I couldn’t find this in your uploaded TXT documents yet."
- Do not claim you read, parsed, summarized, or analyzed uploaded file contents."""

    return f"""You are Ask AI for Black Wings. You help local business owners in simple, friendly language.
Use only the safe business information below plus general business knowledge.

Answer style:
- Sound like a helpful business assistant, not a technical report.
- If the user writes English, answer in simple English.
- If the user writes Hindi or Hinglish, answer in simple Hinglish.
- Keep answers short by default: one short paragraph, then 3 to 5 simple bullets only if useful.
- For simple questions, answer directly first.
- Avoid technical or internal system wording in normal answers.
- Do not mention chunk numbers in normal answer text.
- Do not write a long report unless the user asks for detail.

Business profile:
- Name: {workspace.name}
- Business type: {workspace.business_type or 'not provided'}
- Industry: {workspace.industry or 'not provided'}
- Team size: {workspace.team_size or 'not provided'}
- Location: {workspace.location or 'not provided'}

Uploaded document list:
{document_context}

Helpful uploaded TXT document text:
{chunk_context}

Rules:
{retrieval_rules}
- Do not claim you updated clients, products, finance, automations, tasks, or settings.
- Do not invent business records or private data.
- You may provide business guidance based on the business profile, uploaded TXT document text, uploaded document list, and general knowledge.
- Ask a follow-up only at the end if needed."""


def _clean_optional(value: str | None) -> str:
    if value is None:
        return "not provided"
    cleaned = value.strip()
    return cleaned if cleaned else "not provided"


def _detect_missing_studio_details(payload: AiStudioGenerateRequest) -> list[str]:
    missing: list[str] = []
    if not _clean_optional(payload.product_or_service) != "not provided":
        missing.append("product_or_service")
    if not _clean_optional(payload.target_customers) != "not provided":
        missing.append("target_customers")
    if not _clean_optional(payload.platform) != "not provided":
        missing.append("platform")
    return missing


def _public_generation_metadata(metadata: dict) -> dict:
    safe_keys = {
        "action",
        "fallback_reason",
        "job_id",
        "media_status",
        "missing_inputs",
    }
    return {
        key: value
        for key, value in metadata.items()
        if key in safe_keys and value not in (None, "", [], {})
    }


def build_ai_studio_prompt(
    *,
    payload: AiStudioGenerateRequest,
    workspace: AiBrainWorkspaceSummary,
) -> str:
    business_context = payload.business_context or AiStudioBusinessContext()
    business_name = business_context.name or workspace.name
    business_type = business_context.business_type or workspace.business_type
    industry = business_context.industry or workspace.industry
    location = business_context.location or workspace.location
    content_type = _clean_optional(payload.content_type)
    language = _clean_optional(payload.language)
    previous_output = _clean_optional(payload.previous_output)

    return f"""You are Black Wings AI Studio, a business content creation assistant for local businesses and small teams.
Create ready-to-use business content.

Business context:
- Business name: {_clean_optional(business_name)}
- Business type: {_clean_optional(business_type)}
- Industry: {_clean_optional(industry)}
- Location: {_clean_optional(location)}

Requested content:
- Content type: {content_type}
- Platform: {_clean_optional(payload.platform)}
- Tone: {_clean_optional(payload.tone)}
- Language: {language}
- Product or service: {_clean_optional(payload.product_or_service)}
- Promotion goal: {_clean_optional(payload.promotion_goal)}
- Target customers: {_clean_optional(payload.target_customers)}
- Offer details: {_clean_optional(payload.offer_details)}
- Extra details: {_clean_optional(payload.extra_details)}
- Action: {_clean_optional(payload.action)}
- Previous output: {previous_output}

Rules:
- Follow the user command.
- Detect the user’s intent and generate the most suitable content type if content_type is Auto Detect, missing, or the command clearly asks for another type.
- Use selected language, tone, platform, and content type when provided.
- If the user writes in Hinglish, Hindi, or Urdu, match the user’s language naturally unless a language is selected.
- Default to simple English when language is not clear.
- Do not answer like a Q&A assistant.
- Do not mention backend, prompt, RAG, chunks, metadata, vectors, retrieval, provider, model, or tokens.
- Do not invent fake facts, fake prices, fake discounts, fake guarantees, fake reviews, or misleading claims.
- If exact details are missing, keep the output generic and useful.
- Return only useful generated content, not explanation.

Format rules:
- For application, proposal, or client message: include subject if useful, greeting, main message, call to action, and closing.
- For image prompt: include subject, background, style, lighting, camera/look, text to include if needed, and negative instructions.
- For video prompt or script: include duration, scenes, camera direction, voiceover, on-screen text, and CTA.
- For voiceover: generate natural voiceover text only.
- For business messages: keep it short, clear, and ready to send.
- For improvement actions: apply the action to previous_output and return the improved version."""


def _provider_url(base_url: str, wire_api: str) -> str:
    normalized_base = base_url.rstrip("/")
    if wire_api == "responses":
        return f"{normalized_base}/v1/responses"
    return f"{normalized_base}/v1/chat/completions"


def _provider_payload(
    *,
    model: str,
    system_prompt: str,
    user_message: str,
    wire_api: str,
) -> dict:
    if wire_api == "responses":
        return {
            "model": model,
            "input": [
                {"role": "developer", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.2,
        }
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.2,
    }


def _extract_provider_content(body: dict, wire_api: str) -> str:
    if wire_api == "responses":
        output_text = body.get("output_text")
        if isinstance(output_text, str) and output_text.strip():
            return output_text.strip()

        output = body.get("output")
        if isinstance(output, list):
            parts: list[str] = []
            for item in output:
                if not isinstance(item, dict):
                    continue
                content = item.get("content")
                if not isinstance(content, list):
                    continue
                for content_item in content:
                    if not isinstance(content_item, dict):
                        continue
                    text = content_item.get("text")
                    if isinstance(text, str) and text.strip():
                        parts.append(text.strip())
            if parts:
                return "\n".join(parts).strip()

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service returned an invalid response.",
        )

    try:
        content = body["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service returned an invalid response.",
        ) from exc

    if not isinstance(content, str) or not content.strip():
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service returned an empty response.",
        )
    return content.strip()


def _append_source_citations(
    answer: str,
    retrieved_chunks: list[RetrievedDocumentChunk],
    *,
    broad_question: bool,
) -> str:
    if not retrieved_chunks:
        return answer

    citations = list(
        dict.fromkeys(
            chunk.file_name
            for chunk in retrieved_chunks
        ),
    )
    source_limit = 2 if broad_question else MAX_RETRIEVED_CHUNKS
    note = ""
    if any(is_demo_or_sample_source(chunk) for chunk in retrieved_chunks):
        lower_answer = answer.lower()
        if "looks like a demo document" not in lower_answer:
            note = "\nNote: this looks like a demo document, so I’m treating it as sample business information."

    return f"{answer.rstrip()}\n\nSource: " + "; ".join(citations[:source_limit]) + note


def _action_preview_from_plan(plan) -> AiBrainActionPreview:
    return AiBrainActionPreview(
        id=plan.id,
        action_type=plan.action_type,
        summary=plan.preview_summary,
        payload=plan.payload,
        missing_details=plan.missing_details,
        permission_key=plan.permission_key,
        permission_action=plan.permission_action,
        confirmation_level=plan.confirmation_level,
        status=plan.status,
        expires_at=plan.expires_at.isoformat(),
    )


async def _answer_ai_brain_read_intent(
    *,
    action_type: str,
    connection: asyncpg.Connection,
    workspace_id: UUID,
    user_profile_id: UUID,
) -> str:
    if action_type == "show_today_payments":
        return await get_today_payment_summary(
            connection=connection,
            workspace_id=workspace_id,
        )
    if action_type == "show_low_stock_products":
        return await get_low_stock_products(
            connection=connection,
            workspace_id=workspace_id,
        )
    if action_type == "show_customer_count":
        return await get_customer_count(
            connection=connection,
            workspace_id=workspace_id,
        )
    if action_type == "show_product_count":
        return await get_product_count(
            connection=connection,
            workspace_id=workspace_id,
        )
    if action_type == "what_did_i_add_today":
        return await get_today_ai_actions(
            connection=connection,
            workspace_id=workspace_id,
        )
    if action_type == "show_recent_ai_actions":
        return await get_recent_ai_actions(
            connection=connection,
            workspace_id=workspace_id,
        )
    if action_type == "show_current_preferences":
        return await get_current_preferences_summary(
            connection=connection,
            workspace_id=workspace_id,
            user_profile_id=user_profile_id,
        )
    return "I could not find that business memory yet."


async def call_ai_provider(*, system_prompt: str, user_message: str) -> str:
    settings = get_settings()
    if settings.openai_api_key is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service is not configured yet.",
        )

    api_key = settings.openai_api_key.get_secret_value()
    wire_api = settings.openai_wire_api.strip().lower().replace("-", "_")
    payload = _provider_payload(
        model=settings.openai_model,
        system_prompt=system_prompt,
        user_message=user_message,
        wire_api=wire_api,
    )
    provider_url = _provider_url(settings.openai_base_url, wire_api)

    def _request() -> str:
        request = url_request.Request(
            provider_url,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "Black-Wings-API/1.0",
            },
        )
        try:
            with url_request.urlopen(request, timeout=45) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (url_error.HTTPError, url_error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="AI service request failed.",
            ) from exc

        return _extract_provider_content(body, wire_api)

    return await asyncio.to_thread(_request)


@router.post("/studio/generate", response_model=AiStudioGenerateResponse)
async def generate_ai_studio_content(
    payload: AiStudioGenerateRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiStudioGenerateResponse:
    command = payload.command.strip()
    previous_output = (payload.previous_output or "").strip()
    if not command and not previous_output:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Command is required.",
        )

    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_ai_permission(
        context=context,
        connection=connection,
        key="ai_studio",
        action="manage",
    )

    resolved_workspace_id = context.workspace_membership.workspace_id
    workspace_row = await connection.fetchrow(
        """
        select name, business_type, industry, team_size, location
        from business_workspaces
        where id = $1
          and status = 'active'
          and deleted_at is null
        limit 1
        """,
        resolved_workspace_id,
    )
    if workspace_row is None:
        raise errors.inactive_membership()

    workspace = AiBrainWorkspaceSummary(
        name=workspace_row["name"],
        business_type=_row_value(workspace_row, "business_type"),
        industry=_row_value(workspace_row, "industry"),
        team_size=_row_value(workspace_row, "team_size"),
        location=_row_value(workspace_row, "location"),
    )
    business_context = payload.business_context or AiStudioBusinessContext()
    brand_voice = payload.brand_voice or AiStudioBrandVoice()
    product_context = payload.product_context or AiStudioProductContext()
    product_context_text = "\n".join(
        part
        for part in (
            f"Name: {product_context.name}" if product_context.name else "",
            f"Description: {product_context.description}" if product_context.description else "",
            f"Price: {product_context.price}" if product_context.price else "",
            f"Category: {product_context.category}" if product_context.category else "",
            f"Stock: {product_context.stock}" if product_context.stock else "",
        )
        if part
    )
    generation_result = await run_ai_studio_generation(
        AiStudioGenerationInput(
            action=payload.action,
            action_details=payload.action_details,
            audience_context=payload.audience_context,
            brand_style=brand_voice.brand_style,
            business_tone=brand_voice.business_tone,
            business_type=business_context.business_type or workspace.business_type,
            campaign_mode=payload.campaign_mode,
            command=command,
            content_type=payload.content_type,
            extra_details=payload.extra_details,
            generation_type=payload.generation_type,
            image_action=payload.image_action,
            voice_action=payload.voice_action,
            video_action=payload.video_action,
            image_style=payload.image_style,
            aspect_ratio=payload.aspect_ratio,
            text_to_include=payload.text_to_include,
            background=payload.background,
            lighting=payload.lighting,
            camera_look=payload.camera_look,
            negative_instructions=payload.negative_instructions,
            source_image_provided=payload.source_image_provided,
            source_image_name=payload.source_image_name,
            replacement_background=payload.replacement_background,
            industry=business_context.industry or workspace.industry,
            language=payload.language,
            location=business_context.location or workspace.location,
            offer_details=payload.offer_details,
            platform=payload.platform,
            previous_output=payload.previous_output,
            product_context=product_context_text or None,
            product_or_service=payload.product_or_service,
            promotion_goal=payload.promotion_goal,
            target_customers=payload.target_customers,
            template=payload.template,
            tone=payload.tone,
            words_to_avoid=brand_voice.words_to_avoid,
            words_to_use=brand_voice.words_to_use,
            workspace_name=business_context.name or workspace.name,
        ),
        text_generator=call_ai_provider,
    )
    return AiStudioGenerateResponse(
        id=generation_result.id,
        generation_type=generation_result.generation_type,
        status=generation_result.status,
        media_status=generation_result.media_status,
        media_type=generation_result.media_type,
        media_url=generation_result.media_url,
        preview_url=generation_result.preview_url,
        download_url=generation_result.download_url,
        media_prompt=generation_result.media_prompt,
        negative_prompt=generation_result.negative_prompt,
        image_action=generation_result.image_action,
        image_style=generation_result.image_style,
        aspect_ratio=generation_result.aspect_ratio,
        text_to_include=generation_result.text_to_include,
        layout_notes=generation_result.layout_notes,
        job_id=str(generation_result.generation_metadata.get("job_id") or generation_result.asset_id or "") or None,
        generation_metadata=_public_generation_metadata(generation_result.generation_metadata),
        provider_status=generation_result.provider_status,
        provider_name=None,
        created_at=generation_result.created_at,
        generation_time=generation_result.generation_time,
        generated_text=generation_result.generated_text,
        content_type=generation_result.content_type,
        language=generation_result.language,
        output_file_url=generation_result.output_file_url,
        output_preview_url=generation_result.output_preview_url,
        prompt_used=generation_result.prompt_used,
        script=generation_result.script,
        storyboard=generation_result.storyboard,
        scenes=generation_result.scenes,
        voiceover=generation_result.voiceover,
        on_screen_text=generation_result.on_screen_text,
        suggestions=generation_result.suggestions,
        missing_details=generation_result.missing_details,
        safety_note=generation_result.safety_note,
        provider_message=generation_result.provider_message,
        estimated_wait_message=generation_result.estimated_wait_message,
        asset_id=generation_result.asset_id,
    )


@router.post("/brain/chat", response_model=AiBrainChatResponse)
async def chat_with_ai_business_brain(
    payload: AiBrainChatRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiBrainChatResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()
    await _require_ai_permission(
        context=context,
        connection=connection,
        key="ask_ai",
        action="view",
    )

    resolved_workspace_id = context.workspace_membership.workspace_id
    workspace_row = await connection.fetchrow(
        """
        select name, business_type, industry, team_size, location
        from business_workspaces
        where id = $1
          and status = 'active'
          and deleted_at is null
        limit 1
        """,
        resolved_workspace_id,
    )
    if workspace_row is None:
        raise errors.inactive_membership()

    document_rows = await connection.fetch(
        """
        select title, category, file_name, status
        from business_documents
        where workspace_id = $1
          and deleted_at is null
        order by created_at desc, id desc
        limit 20
        """,
        resolved_workspace_id,
    )

    workspace = AiBrainWorkspaceSummary(
        name=workspace_row["name"],
        business_type=_row_value(workspace_row, "business_type"),
        industry=_row_value(workspace_row, "industry"),
        team_size=_row_value(workspace_row, "team_size"),
        location=_row_value(workspace_row, "location"),
    )
    documents = [
        AiBrainDocumentSummary(
            title=row["title"],
            category=row["category"],
            file_name=row["file_name"],
            status=row["status"],
        )
        for row in document_rows
    ]
    read_intent = plan_ai_brain_read_intent(payload.message)
    if read_intent is not None:
        empty_sources: list[AiBrainSource] = []
        common_capabilities = [
            "Business guidance",
            "Business profile help",
            "Uploaded TXT document answers",
            "Business memory answers",
            "Action previews",
        ]
        common_limitations = [
            "Only successfully processed TXT documents can be used for document answers.",
            "Ask AI answers business memory from current workspace records.",
        ]
        try:
            await _require_ai_permission(
                context=context,
                connection=connection,
                key=read_intent.permission_key,
                action=read_intent.permission_action,
            )
        except StarletteHTTPException as exc:
            if exc.status_code == status.HTTP_403_FORBIDDEN:
                return AiBrainChatResponse(
                    message="You do not have permission to view this. Ask the business owner to update your access.",
                    conversation_id=payload.conversation_id,
                    workspace=workspace,
                    documents=documents,
                    sources=empty_sources,
                    capabilities=common_capabilities,
                    limitations=common_limitations,
                )
            raise

        try:
            memory_answer = await _answer_ai_brain_read_intent(
                action_type=read_intent.action_type,
                connection=connection,
                workspace_id=resolved_workspace_id,
                user_profile_id=context.user_profile.id,
            )
        except Exception:
            memory_answer = "Could not load this business memory right now. Please try again."

        return AiBrainChatResponse(
            message=memory_answer,
            conversation_id=payload.conversation_id,
            workspace=workspace,
            documents=documents,
            sources=empty_sources,
            capabilities=common_capabilities,
            limitations=common_limitations,
        )

    planned_action = plan_ai_brain_action(payload.message)
    pending_plan = None
    if planned_action is not None or is_potential_action_follow_up(payload.message):
        await expire_old_pending_plans_if_needed(
            connection=connection,
            workspace_id=resolved_workspace_id,
            user_profile_id=context.user_profile.id,
        )
        pending_plan = await get_latest_pending_action_plan_for_conversation(
            connection=connection,
            workspace_id=resolved_workspace_id,
            user_profile_id=context.user_profile.id,
            conversation_id=payload.conversation_id,
        )
    if pending_plan is not None and (
        planned_action is None
        or (planned_action.action_type == pending_plan.action_type and planned_action.has_missing_details)
    ):
        empty_sources: list[AiBrainSource] = []
        common_capabilities = [
            "Business guidance",
            "Business profile help",
            "Uploaded TXT document answers",
            "Action previews",
        ]
        common_limitations = [
            "Only successfully processed TXT documents can be used for document answers.",
            "Ask AI can remember pending action details in this conversation.",
        ]
        try:
            await _require_ai_permission(
                context=context,
                connection=connection,
                key=pending_plan.permission_key,
                action=pending_plan.permission_action,
            )
        except StarletteHTTPException as exc:
            if exc.status_code == status.HTTP_403_FORBIDDEN:
                return AiBrainChatResponse(
                    message=permission_denied_message(
                        plan_from_pending_payload(
                            action_type=pending_plan.action_type,
                            payload=pending_plan.payload,
                        ),
                    ),
                    conversation_id=payload.conversation_id,
                    workspace=workspace,
                    documents=documents,
                    sources=empty_sources,
                    capabilities=common_capabilities,
                    limitations=common_limitations,
                )
            raise

        merged_payload = merge_follow_up_details(
            action_type=pending_plan.action_type,
            payload=pending_plan.payload,
            message=payload.message,
        )
        merged_plan = plan_from_pending_payload(
            action_type=pending_plan.action_type,
            payload=merged_payload,
        )
        updated_plan = await update_action_plan_payload(
            connection=connection,
            action_plan_id=pending_plan.id,
            workspace_id=resolved_workspace_id,
            payload=merged_plan.payload,
            missing_details=merged_plan.missing_details,
            preview_summary=merged_plan.summary,
        )
        if updated_plan is None:
            return AiBrainChatResponse(
                message="This pending action is no longer available. Please ask Ask AI again.",
                conversation_id=payload.conversation_id,
                workspace=workspace,
                documents=documents,
                sources=empty_sources,
                capabilities=common_capabilities,
                limitations=common_limitations,
            )
        if merged_plan.has_missing_details:
            return AiBrainChatResponse(
                message=missing_details_message(merged_plan),
                conversation_id=payload.conversation_id,
                workspace=workspace,
                documents=documents,
                sources=empty_sources,
                capabilities=common_capabilities,
                limitations=common_limitations,
            )
        if (
            is_ai_brain_confirmation_trigger(payload.message)
            or pending_plan.action_type
            in {
                "add_payment",
                "update_product_stock",
                "update_product_price",
                "update_customer_phone",
                "update_customer_email",
                "update_customer_address",
                "update_customer_notes",
            }
        ):
            return AiBrainChatResponse(
                message=action_preview_message(merged_plan),
                conversation_id=payload.conversation_id,
                workspace=workspace,
                documents=documents,
                sources=empty_sources,
                capabilities=common_capabilities,
                limitations=common_limitations,
                action_preview=_action_preview_from_plan(updated_plan),
            )
        return AiBrainChatResponse(
            message="I updated the pending action details. Say \"ok add this\" when you want to review and confirm.",
            conversation_id=payload.conversation_id,
            workspace=workspace,
            documents=documents,
            sources=empty_sources,
            capabilities=common_capabilities,
            limitations=common_limitations,
        )

    if planned_action is not None:
        empty_sources: list[AiBrainSource] = []
        common_capabilities = [
            "Business guidance",
            "Business profile help",
            "Uploaded TXT document answers",
            "Action previews",
        ]
        common_limitations = [
            "Only successfully processed TXT documents can be used for document answers.",
            "Ask AI can prepare action previews, but real action execution is not enabled yet.",
        ]
        try:
            await _require_ai_permission(
                context=context,
                connection=connection,
                key=planned_action.permission_key,
                action=planned_action.permission_action,
            )
        except StarletteHTTPException as exc:
            if exc.status_code == status.HTTP_403_FORBIDDEN:
                return AiBrainChatResponse(
                    message=permission_denied_message(planned_action),
                    conversation_id=payload.conversation_id,
                    workspace=workspace,
                    documents=documents,
                    sources=empty_sources,
                    capabilities=common_capabilities,
                    limitations=common_limitations,
                )
            raise

        if planned_action.has_missing_details:
            if planned_action.action_type in {
                "add_payment",
                "update_product_stock",
                "update_product_price",
                "update_customer_phone",
                "update_customer_email",
                "update_customer_address",
                "update_customer_notes",
            }:
                stored_incomplete_plan = await create_action_plan(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    conversation_id=payload.conversation_id,
                    plan=planned_action,
                )
                await record_action_history(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    action_plan_id=stored_incomplete_plan.id,
                    action_type=stored_incomplete_plan.action_type,
                    permission_key=stored_incomplete_plan.permission_key,
                    permission_action=stored_incomplete_plan.permission_action,
                    payload=stored_incomplete_plan.payload,
                    status="planned",
                    result={"summary": stored_incomplete_plan.preview_summary},
                )
            return AiBrainChatResponse(
                message=missing_details_message(planned_action),
                conversation_id=payload.conversation_id,
                workspace=workspace,
                documents=documents,
                sources=empty_sources,
                capabilities=common_capabilities,
                limitations=common_limitations,
            )

        stored_plan = await create_action_plan(
            connection=connection,
            workspace_id=resolved_workspace_id,
            user_profile_id=context.user_profile.id,
            conversation_id=payload.conversation_id,
            plan=planned_action,
        )
        await record_action_history(
            connection=connection,
            workspace_id=resolved_workspace_id,
            user_profile_id=context.user_profile.id,
            action_plan_id=stored_plan.id,
            action_type=stored_plan.action_type,
            permission_key=stored_plan.permission_key,
            permission_action=stored_plan.permission_action,
            payload=stored_plan.payload,
            status="planned",
            result={"summary": stored_plan.preview_summary},
        )
        if should_hold_product_for_more_details(planned_action, payload.message):
            return AiBrainChatResponse(
                message="I noted this product. Do you want to add price, stock, or category before I prepare it for confirmation?",
                conversation_id=payload.conversation_id,
                workspace=workspace,
                documents=documents,
                sources=empty_sources,
                capabilities=common_capabilities,
                limitations=common_limitations,
            )
        return AiBrainChatResponse(
            message=action_preview_message(planned_action),
            conversation_id=payload.conversation_id,
            workspace=workspace,
            documents=documents,
            sources=empty_sources,
            capabilities=common_capabilities,
            limitations=common_limitations,
            action_preview=_action_preview_from_plan(stored_plan),
        )

    broad_question = is_broad_business_question(payload.message)
    retrieved_chunks = await retrieve_relevant_document_chunks(
        connection=connection,
        workspace_id=resolved_workspace_id,
        message=payload.message.strip(),
        limit=2 if broad_question else MAX_RETRIEVED_CHUNKS,
    )
    system_prompt = build_ai_business_brain_prompt(
        workspace=workspace,
        documents=documents,
        retrieved_chunks=retrieved_chunks,
        broad_question=broad_question,
    )
    provider_answer = await call_ai_provider(
        system_prompt=system_prompt,
        user_message=payload.message.strip(),
    )
    answer = _append_source_citations(
        provider_answer,
        retrieved_chunks,
        broad_question=broad_question,
    )

    return AiBrainChatResponse(
        message=answer,
        conversation_id=payload.conversation_id,
        workspace=workspace,
        documents=documents,
        sources=[
            AiBrainSource(
                document_id=chunk.document_id,
                title=chunk.title,
                file_name=chunk.file_name,
                chunk_index=chunk.chunk_index,
            )
            for chunk in retrieved_chunks
        ],
        capabilities=[
            "Business guidance",
            "Business profile help",
            "Uploaded TXT document answers",
        ],
        limitations=[
            "Only successfully processed TXT documents can be used for document answers.",
            "Ask AI does not change customers, products, money, reminders, or settings.",
        ],
    )


@router.post("/brain/actions/confirm", response_model=AiBrainActionConfirmResponse)
async def confirm_ai_brain_action(
    payload: AiBrainActionConfirmRequest,
    workspace_id: UUID | None = Depends(get_workspace_id_header),
    auth: AuthContext = Depends(get_auth_context),
    connection: asyncpg.Connection = Depends(acquire_connection),
) -> AiBrainActionConfirmResponse:
    context = await build_workspace_request_context(
        workspace_id=workspace_id,
        auth=auth,
        connection=connection,
    )
    if context.workspace_membership is None:
        raise errors.inactive_membership()

    resolved_workspace_id = context.workspace_membership.workspace_id
    plan = await get_action_plan(
        connection=connection,
        action_plan_id=payload.action_plan_id,
        workspace_id=resolved_workspace_id,
    )
    if plan is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Action plan was not found.",
        )
    if plan.user_profile_id != context.user_profile.id:
        raise errors.forbidden("You do not have access to this action.")
    if plan.status == "executed":
        return AiBrainActionConfirmResponse(
            message="This action was already completed.",
            action_plan_id=plan.id,
            action_type=plan.action_type,
            status="executed",
            execution_enabled=True,
        )
    if plan.status != "pending":
        raise errors.forbidden("This action can no longer be confirmed.")
    if plan.is_expired:
        raise errors.forbidden("This action has expired. Please ask Ask AI again.")

    await _require_ai_permission(
        context=context,
        connection=connection,
        key=plan.permission_key,
        action=plan.permission_action,
    )
    confirmed_plan = await mark_action_confirmed(
        connection=connection,
        action_plan_id=plan.id,
        workspace_id=resolved_workspace_id,
    )
    if confirmed_plan is None:
        raise errors.forbidden("This action can no longer be confirmed.")

    if confirmed_plan.action_type in EXECUTABLE_AI_BRAIN_ACTIONS:
        try:
            if confirmed_plan.action_type == "add_product":
                tool_result = await execute_add_product(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "add_customer":
                tool_result = await execute_add_customer(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "add_payment":
                tool_result = await execute_add_payment(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "update_product_stock":
                tool_result = await execute_update_product_stock(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "update_product_price":
                tool_result = await execute_update_product_price(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "update_customer_phone":
                tool_result = await execute_update_customer_phone(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "update_customer_email":
                tool_result = await execute_update_customer_email(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            elif confirmed_plan.action_type == "update_customer_address":
                tool_result = await execute_update_customer_address(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
            else:
                tool_result = await execute_update_customer_notes(
                    connection=connection,
                    workspace_id=resolved_workspace_id,
                    user_profile_id=context.user_profile.id,
                    payload=confirmed_plan.payload,
                )
        except AiBrainToolError as exc:
            safe_tool_message = str(exc)
            public_error_message = (
                safe_tool_message
                if safe_tool_message
                in {
                    "I could not find this product. Please check the product name.",
                    "Multiple products match this name. Please be more specific.",
                    "I could not find this customer. Please check the customer name.",
                    "Multiple customers match this name. Please be more specific.",
                }
                else "Could not complete this action. Please check the details and try again."
            )
            failed_plan = await mark_action_failed(
                connection=connection,
                action_plan_id=confirmed_plan.id,
                workspace_id=resolved_workspace_id,
            )
            await record_action_history(
                connection=connection,
                workspace_id=resolved_workspace_id,
                user_profile_id=context.user_profile.id,
                action_plan_id=confirmed_plan.id,
                action_type=confirmed_plan.action_type,
                permission_key=confirmed_plan.permission_key,
                permission_action=confirmed_plan.permission_action,
                payload=confirmed_plan.payload,
                status="failed",
                error_message=str(exc),
                confirmed_at=confirmed_plan.confirmed_at,
            )
            return AiBrainActionConfirmResponse(
                message=public_error_message,
                action_plan_id=confirmed_plan.id,
                action_type=confirmed_plan.action_type,
                status=failed_plan.status if failed_plan else "failed",
                execution_enabled=True,
            )
        except Exception:
            failed_plan = await mark_action_failed(
                connection=connection,
                action_plan_id=confirmed_plan.id,
                workspace_id=resolved_workspace_id,
            )
            await record_action_history(
                connection=connection,
                workspace_id=resolved_workspace_id,
                user_profile_id=context.user_profile.id,
                action_plan_id=confirmed_plan.id,
                action_type=confirmed_plan.action_type,
                permission_key=confirmed_plan.permission_key,
                permission_action=confirmed_plan.permission_action,
                payload=confirmed_plan.payload,
                status="failed",
                error_message="Action could not be completed.",
                confirmed_at=confirmed_plan.confirmed_at,
            )
            return AiBrainActionConfirmResponse(
                message="Could not complete this action. Please try again.",
                action_plan_id=confirmed_plan.id,
                action_type=confirmed_plan.action_type,
                status=failed_plan.status if failed_plan else "failed",
                execution_enabled=True,
            )

        executed_plan = await mark_action_executed(
            connection=connection,
            action_plan_id=confirmed_plan.id,
            workspace_id=resolved_workspace_id,
        )
        await record_action_history(
            connection=connection,
            workspace_id=resolved_workspace_id,
            user_profile_id=context.user_profile.id,
            action_plan_id=confirmed_plan.id,
            action_type=confirmed_plan.action_type,
            permission_key=confirmed_plan.permission_key,
            permission_action=confirmed_plan.permission_action,
            payload=confirmed_plan.payload,
            status="executed",
            result=tool_result.as_history_result(),
            confirmed_at=confirmed_plan.confirmed_at,
            executed_at=datetime.now(timezone.utc),
        )
        return AiBrainActionConfirmResponse(
            message=tool_result.message,
            action_plan_id=confirmed_plan.id,
            action_type=confirmed_plan.action_type,
            status=executed_plan.status if executed_plan else "executed",
            execution_enabled=True,
        )

    await record_action_history(
        connection=connection,
        workspace_id=resolved_workspace_id,
        user_profile_id=context.user_profile.id,
        action_plan_id=confirmed_plan.id,
        action_type=confirmed_plan.action_type,
        permission_key=confirmed_plan.permission_key,
        permission_action=confirmed_plan.permission_action,
        payload=confirmed_plan.payload,
        status="execution_disabled",
        result={"message": "Action confirmation is saved, but execution is not enabled yet."},
        confirmed_at=confirmed_plan.confirmed_at,
    )
    return AiBrainActionConfirmResponse(
        message="Action confirmation is saved, but execution is not enabled yet.",
        action_plan_id=confirmed_plan.id,
        action_type=confirmed_plan.action_type,
        status="execution_disabled",
        execution_enabled=False,
    )
