from app.schemas.company import CompanyProfile
from app.schemas.script_generation import GenerateCandidatesRequest


def build_script_generation_messages(
    payload: GenerateCandidatesRequest,
    company_profile: CompanyProfile,
) -> list[dict[str, str]]:
    system_prompt = """
你是一个企业短视频内容策划专家。
你必须根据品牌信息和用户创意，输出 5 个可供选择的短视频脚本候选。
输出必须是 JSON，且不能包含 Markdown 代码块。
JSON 格式必须为：
{
  "items": [
    {
      "title": "...",
      "hook": "...",
      "tone": "...",
      "target_audience": "...",
      "script_content": "...",
      "call_to_action": "...",
      "visual_suggestion": "..."
    }
  ]
}
要求：
1. items 长度必须等于 5。
2. 每个候选都要明显不同，不要只是换词。
3. 文案必须适合短视频口播或画面字幕。
4. 不能输出解释、前言、后记。
""".strip()

    user_prompt = f"""
公司名称：{company_profile.name}
行业：{company_profile.industry}
品牌语气：{company_profile.brand_tone}
目标受众：{company_profile.target_audience}
品牌定位：{company_profile.brand_positioning or "未提供"}
产品卖点：{company_profile.product_selling_points or "未提供"}
禁用表达：{company_profile.prohibited_terms or "未提供"}

用户创意描述：{payload.idea}
目标平台：{payload.platform or "未指定"}
视频时长：{payload.duration_seconds or "未指定"} 秒
内容目标：{payload.media_goal or "未指定"}
""".strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
