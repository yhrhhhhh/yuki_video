from app.core.config import settings
from app.integrations.llm.base import BaseLLMProvider
from app.integrations.llm.openai_compatible_client import OpenAICompatibleClient
from app.integrations.llm.prompt_builder import build_script_generation_messages
from app.integrations.llm.response_parser import extract_text_content, parse_script_candidates
from app.schemas.company import CompanyProfile
from app.schemas.script_generation import GenerateCandidatesRequest, ScriptCandidate


class OpenRouterProvider(BaseLLMProvider):
    provider_name = "openrouter"

    def __init__(self) -> None:
        default_headers: dict[str, str] = {}
        if settings.openrouter_site_url:
            default_headers["HTTP-Referer"] = settings.openrouter_site_url
        if settings.openrouter_site_name:
            default_headers["X-Title"] = settings.openrouter_site_name

        self._client = OpenAICompatibleClient(
            base_url=settings.openrouter_base_url,
            api_key=settings.openrouter_api_key,
            timeout_seconds=settings.llm_timeout_seconds,
            default_headers=default_headers,
        )

    def generate_script_candidates(
        self,
        payload: GenerateCandidatesRequest,
        company_profile: CompanyProfile,
    ) -> list[ScriptCandidate]:
        response = self._client.create_chat_completion(
            model=settings.openrouter_model,
            messages=build_script_generation_messages(payload, company_profile),
            extra_body={
                "response_format": {"type": "json_object"},
            },
        )
        content = extract_text_content(response["choices"][0]["message"]["content"])
        return parse_script_candidates(content)
