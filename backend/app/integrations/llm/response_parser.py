import json

from app.core.exceptions import BadRequestError
from app.schemas.script_generation import ScriptCandidate


def parse_script_candidates(raw_content: str) -> list[ScriptCandidate]:
    json_payload = _extract_json_object(raw_content)
    items = json_payload.get("items")
    if not isinstance(items, list) or len(items) != 5:
        raise BadRequestError("LLM response did not return exactly 5 script candidates.")

    return [
        ScriptCandidate(
            id=f"llm-candidate-{index}",
            title=_string_field(item, "title"),
            hook=_string_field(item, "hook"),
            tone=_string_field(item, "tone"),
            target_audience=_string_field(item, "target_audience"),
            script_content=_string_field(item, "script_content"),
            call_to_action=_string_field(item, "call_to_action"),
            visual_suggestion=_string_field(item, "visual_suggestion"),
        )
        for index, item in enumerate(items, start=1)
    ]


def extract_text_content(message_content: str | list[dict] | None) -> str:
    if isinstance(message_content, str):
        return message_content

    if isinstance(message_content, list):
        fragments = [
            fragment.get("text", "")
            for fragment in message_content
            if isinstance(fragment, dict) and fragment.get("type") == "text"
        ]
        return "\n".join(fragment for fragment in fragments if fragment)

    raise BadRequestError("LLM response content is empty.")


def _extract_json_object(raw_content: str) -> dict:
    content = raw_content.strip()
    if content.startswith("```"):
        content = _strip_markdown_fence(content)

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or start >= end:
            raise BadRequestError("Unable to parse LLM JSON response.")
        return json.loads(content[start : end + 1])


def _strip_markdown_fence(content: str) -> str:
    lines = content.splitlines()
    if len(lines) >= 3 and lines[0].startswith("```") and lines[-1].startswith("```"):
        return "\n".join(lines[1:-1]).strip()
    return content


def _string_field(item: dict, field_name: str) -> str:
    value = item.get(field_name)
    if not isinstance(value, str) or not value.strip():
        raise BadRequestError(f"LLM response missing field: {field_name}.")
    return value.strip()
