from app.domain.enums import MediaType
from app.schemas.media_task import CreateMediaTaskRequest, MediaGenerationSource


def build_media_prompt(
    payload: CreateMediaTaskRequest,
    source: MediaGenerationSource,
) -> str:
    media_label = "短视频" if payload.media_type == MediaType.video else "图片"
    duration_line = f"时长：{payload.duration_seconds} 秒" if payload.duration_seconds else "时长：未指定"
    style_line = f"风格补充：{payload.style_hint}" if payload.style_hint else "风格补充：未指定"
    asset_lines = (
        "\n".join(
            [
                f"- {'参考图片' if asset.asset_type == MediaType.image else '参考视频'}：{asset.original_filename}（{asset.public_path}）"
                for asset in source.company_assets
            ]
        )
        if source.company_assets
        else "未上传公司参考素材"
    )

    return f"""
请根据以下脚本内容生成{media_label}：
标题：{source.title}
开场钩子：{source.hook}
脚本正文：{source.script_content}
行动号召：{source.call_to_action}
画面建议：{source.visual_suggestion}
公司参考素材：
{asset_lines}
画面比例：{payload.aspect_ratio}
{duration_line}
{style_line}
""".strip()
