"""Prompt helpers for AI Studio content generation."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AiStudioPromptInput:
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
    generation_type: str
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


def clean_optional(value: str | None) -> str:
    if value is None:
        return "not provided"
    cleaned = value.strip()
    return cleaned if cleaned else "not provided"


def build_ai_studio_prompt(prompt_input: AiStudioPromptInput) -> str:
    media_rules = {
        "text": "- Return ready-to-copy text content only.",
        "image": (
            "- Create a professional image generation prompt for the selected image action.\n"
            "- Use clear sections: Image prompt, Negative prompt, Recommended aspect ratio, Image style, "
            "Text to include, Layout/composition, Background, Lighting, Camera/look, Quality settings, Missing details.\n"
            "- For source-image actions, write useful edit instructions and do not claim an edited image exists unless a real image URL is returned."
        ),
        "voice": (
            "- Create structured voice output for the selected voice action.\n"
            "- Use clear sections: Voiceover script, Tone direction, Language, Speed/style suggestion, Voice style, "
            "Duration estimate, Pronunciation notes, CTA line, Missing details.\n"
            "- The script should sound natural when spoken aloud and should be ready for text-to-speech or recording."
        ),
        "video": (
            "- Create structured video output for the selected video action.\n"
            "- Use clear sections: Video concept, Duration, Scene breakdown, Shot list, Voiceover script, "
            "On-screen text, Background music suggestion, Visual style, Aspect ratio, Platform, CTA ending, Missing details, Safety note.\n"
            "- The plan should be ready for a video generator, editor, or local business content creator."
        ),
    }
    campaign_rules = """
Campaign mode:
- Create a complete campaign pack with: WhatsApp message, Instagram caption, poster text, short video script, 5 headlines, and 5 CTA options.
- Keep each part ready to copy and use.
""" if prompt_input.campaign_mode else ""
    brand_voice_rules = f"""
Brand voice:
- Brand style: {clean_optional(prompt_input.brand_style)}
- Business tone: {clean_optional(prompt_input.business_tone)}
- Words to use: {clean_optional(prompt_input.words_to_use)}
- Words to avoid: {clean_optional(prompt_input.words_to_avoid)}
"""
    return f"""You are Black Wings AI Studio, a business content creation assistant for local businesses and small teams.
Create useful business content for the requested output type.

Business context:
- Business name: {clean_optional(prompt_input.workspace_name)}
- Business type: {clean_optional(prompt_input.business_type)}
- Industry: {clean_optional(prompt_input.industry)}
- Location: {clean_optional(prompt_input.location)}

Request:
- Generation type: {prompt_input.generation_type}
- Image action: {clean_optional(prompt_input.image_action)}
- Voice action: {clean_optional(prompt_input.voice_action)}
- Video action: {clean_optional(prompt_input.video_action)}
- Source image provided: {"yes" if prompt_input.source_image_provided else "no"}
- Source image name: {clean_optional(prompt_input.source_image_name)}
- Content type: {clean_optional(prompt_input.content_type)}
- Template: {clean_optional(prompt_input.template)}
- Platform: {clean_optional(prompt_input.platform)}
- Tone: {clean_optional(prompt_input.tone)}
- Language: {clean_optional(prompt_input.language)}
- Product or service: {clean_optional(prompt_input.product_or_service)}
- Product context: {clean_optional(prompt_input.product_context)}
- Promotion goal: {clean_optional(prompt_input.promotion_goal)}
- Target customers: {clean_optional(prompt_input.target_customers)}
- Audience context: {clean_optional(prompt_input.audience_context)}
- Offer details: {clean_optional(prompt_input.offer_details)}
- Extra details: {clean_optional(prompt_input.extra_details)}
- Image style: {clean_optional(prompt_input.image_style)}
- Aspect ratio: {clean_optional(prompt_input.aspect_ratio)}
- Text to include: {clean_optional(prompt_input.text_to_include)}
- Background: {clean_optional(prompt_input.background)}
- Replacement background: {clean_optional(prompt_input.replacement_background)}
- Lighting: {clean_optional(prompt_input.lighting)}
- Camera/look: {clean_optional(prompt_input.camera_look)}
- Negative instructions: {clean_optional(prompt_input.negative_instructions)}
- Action: {clean_optional(prompt_input.action)}
- Action details: {clean_optional(prompt_input.action_details)}
- Previous output: {clean_optional(prompt_input.previous_output)}

{brand_voice_rules}

Rules:
- Follow the user command.
- Detect the user’s intent and generate the most suitable content format if content type is Auto Detect or missing.
- Use template, brand voice, product context, and audience context when provided.
- Use selected language, tone, platform, and content type when provided.
- If the user writes in Hinglish, Hindi, or Urdu, match naturally unless a language is selected.
- Default to simple professional English when language is not clear.
- Do not answer like a Q&A assistant.
- Do not mention backend, prompt, RAG, chunks, metadata, vectors, retrieval, provider, model, or tokens.
- Do not invent fake facts, fake prices, fake discounts, fake guarantees, fake reviews, or misleading claims.
- If exact details are missing, keep the output generic and useful.
- Return only useful generated content, not explanation.
- For action values like create_3_variations, create_5_headlines, create_cta_options, make_more_professional, make_more_persuasive, make_more_simple, translate, or change_tone, apply the action to the previous output and return the revised content.
- Add a clear call to action when it fits the requested content.
- Keep the output platform-ready and easy for a local business owner to use.
{media_rules.get(prompt_input.generation_type, media_rules["text"])}
{campaign_rules}

Format rules:
- For application, proposal, or client message: include subject if useful, greeting, main message, call to action, and closing.
- For business messages: keep it short, clear, and ready to send.
- For improvement actions: apply the action to previous output and return the improved version."""
