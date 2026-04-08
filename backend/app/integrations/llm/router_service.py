from functools import lru_cache

from app.integrations.llm.base import BaseLLMProvider
from app.integrations.llm.deepseek_provider import DeepSeekProvider
from app.integrations.llm.qwen_provider import QwenProvider
from app.schemas.company import CompanyProfile
from app.schemas.script_generation import GenerateCandidatesRequest, ScriptCandidate


class LLMRouterService:
    def __init__(
        self,
        primary_provider: BaseLLMProvider,
        fallback_provider: BaseLLMProvider,
    ) -> None:
        self._primary_provider = primary_provider
        self._fallback_provider = fallback_provider

    def generate_script_candidates(
        self,
        payload: GenerateCandidatesRequest,
        company_profile: CompanyProfile,
    ) -> list[ScriptCandidate]:
        try:
            return self._primary_provider.generate_script_candidates(payload, company_profile)
        except Exception:
            return self._fallback_provider.generate_script_candidates(payload, company_profile)


@lru_cache
def get_llm_router_service() -> LLMRouterService:
    return LLMRouterService(
        primary_provider=DeepSeekProvider(),
        fallback_provider=QwenProvider(),
    )
