from abc import ABC, abstractmethod

from app.schemas.company import CompanyProfile
from app.schemas.script_generation import GenerateCandidatesRequest, ScriptCandidate


class BaseLLMProvider(ABC):
    provider_name: str

    @abstractmethod
    def generate_script_candidates(
        self,
        payload: GenerateCandidatesRequest,
        company_profile: CompanyProfile,
    ) -> list[ScriptCandidate]:
        raise NotImplementedError
