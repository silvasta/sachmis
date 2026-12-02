"""
Intermediate Storage

.
"""

import mimetypes
from collections.abc import Sequence
from pathlib import Path

from google.genai import Client, types


def build_user_content(
    text: str,
    image_paths: Sequence[Path] = (),
    file_refs: Sequence[tuple[str, str]] = (),  # (file_uri, mime_type)
) -> types.Content:
    parts: list[types.Part] = []

    for uri, mime in file_refs:
        parts.append(types.Part.from_uri(file_uri=uri, mime_type=mime))

    for img_path in image_paths:
        mime, _ = mimetypes.guess_type(img_path)
        parts.append(
            types.Part.from_bytes(
                data=img_path.read_bytes(),
                mime_type=mime or "image/png",
            )
        )

    parts.append(types.Part.from_text(text=text))
    return types.Content(role="user", parts=parts)


def rebuild_model_content(
    raw_content_json: dict | None,
    fallback_text: str,
) -> types.Content:
    """Lossless restore for Gemini turns; plain-text fallback for cross-provider turns."""
    if raw_content_json is not None:
        return types.Content.model_validate(raw_content_json)
    return types.Content(
        role="model",
        parts=[types.Part.from_text(text=fallback_text)],
    )


def build_dialogue_contents(
    ancestors: Sequence[Sprout],
    current: Sprout,
) -> list[types.Content]:
    """Flatten root->parent DAG path + current prompt into alternating Content."""
    contents: list[types.Content] = []

    for node in ancestors:
        contents.append(
            build_user_content(
                text=node.prompt.content,
                image_paths=node.prompt.image_paths,
                file_refs=resolve_fresh_google_uris(node.prompt.files),
            )
        )
        contents.append(
            rebuild_model_content(
                raw_content_json=node.response.provider_content,  # saved via model_dump(mode="json")
                fallback_text=node.response.content,
            )
        )

    contents.append(
        build_user_content(
            text=current.prompt.content,
            image_paths=current.prompt.image_paths,
            file_refs=resolve_fresh_google_uris(current.prompt.files),
        )
    )
    return contents


def send_turn(
    client: Client,
    model_name: str,
    contents: list[types.Content],
    *,
    system_instruction: str | None = None,
    thinking_budget: int | None = None,
) -> tuple[types.GenerateContentResponse, dict | None]:
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        thinking_config=(
            types.ThinkingConfig(thinking_budget=thinking_budget)
            if thinking_budget is not None
            else None
        ),
    )
    response = client.models.generate_content(
        model=model_name,
        contents=contents,
        config=config,
    )

    # Persist this dict on Sprout.response.provider_content for lossless replay
    model_content_dump = (
        response.candidates[0].content.model_dump(mode="json")
        if response.candidates and response.candidates[0].content
        else None
    )
    return response, model_content_dump
