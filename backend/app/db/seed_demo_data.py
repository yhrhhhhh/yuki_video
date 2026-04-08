from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.company import Company


def seed_demo_companies() -> None:
    demo_companies = [
        {
            "name": "星澜科技",
            "industry": "AI SaaS",
            "brand_tone": "专业、可信、增长导向",
            "target_audience": "中大型企业市场负责人",
            "brand_positioning": "为企业提供高效率的 AI 内容自动化能力。",
            "product_selling_points": "脚本生成、内容生产提效、品牌一致性。",
            "prohibited_terms": "夸大收益、绝对化承诺。",
        },
        {
            "name": "云脉医疗",
            "industry": "医疗服务",
            "brand_tone": "温和、可靠、科普化",
            "target_audience": "城市家庭与白领人群",
            "brand_positioning": "通过标准化医疗服务提升就诊体验。",
            "product_selling_points": "快速预约、专业医生、流程透明。",
            "prohibited_terms": "保证治愈、绝对无风险。",
        },
    ]

    with SessionLocal() as session:
        for payload in demo_companies:
            existing_company = session.scalar(select(Company.id).where(Company.name == payload["name"]))
            if existing_company is not None:
                continue

            session.add(Company(**payload))

        session.commit()


if __name__ == "__main__":
    seed_demo_companies()
