from datetime import datetime, timedelta
from db import db
from models import Healtharea, News, Resourcestate


def seed_news():
    published_state = Resourcestate.query.filter_by(state="Publicado").first()
    if not published_state:
        raise RuntimeError("Seed base não criou o estado 'Publicado'.")

    now = datetime.now().replace(minute=0, second=0, microsecond=0)

    news_data = [
        {
            "title": "Nova Linha de Apoio Psicológico Disponível para Estudantes",
            "description": "O projeto ALFAS reforça o acompanhamento em saúde mental com sessões gratuitas de aconselhamento e prevenção do burnout.",
            "author": "Equipa ALFAS",
            "news_date": now - timedelta(days=2),
            "img_url": None,
            "healtharea_title": "Saúde Mental",
        },
        {
            "title": "Guia Prático para Melhorar a Qualidade do Sono em Época de Avaliação",
            "description": "Especialistas partilham estratégias simples para regular o ritmo circadiano e recuperar energia durante períodos de maior exigência.",
            "author": "Dra. Sofia Martins",
            "news_date": now - timedelta(days=5),
            "img_url": None,
            "healtharea_title": "Sono",
        },
        {
            "title": "Alimentação Equilibrada: Mitos e Verdades sobre Suplementos",
            "description": "Saiba quando a suplementação é realmente necessária e como garantir todos os nutrientes através da alimentação diária.",
            "author": "Dr. Rui Carvalho",
            "news_date": now - timedelta(days=9),
            "img_url": None,
            "healtharea_title": "Alimentação e Nutrição",
        },
        {
            "title": "Campanha de Sensibilização para Relações Saudáveis e Prevenção",
            "description": "Iniciativa promove o diálogo informado sobre saúde sexual, consentimento e acesso a rastreios gratuitos.",
            "author": "Equipa ALFAS",
            "news_date": now - timedelta(days=14),
            "img_url": None,
            "healtharea_title": "Sexualidade",
        },
    ]

    for item in news_data:
        if News.query.filter_by(title=item["title"]).first():
            continue

        healtharea = Healtharea.query.filter_by(title=item["healtharea_title"]).first()
        if not healtharea:
            continue

        db.session.add(
            News(
                title=item["title"],
                description=item["description"],
                author=item["author"],
                news_date=item["news_date"],
                img_url=item["img_url"],
                healtharea_id=healtharea.id,
                resourcestate_id=published_state.id,
            )
        )