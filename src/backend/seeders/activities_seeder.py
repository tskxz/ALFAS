from datetime import datetime, timedelta
from db import db
from models import Activity, Healtharea, Resourcestate


def seed_activities():
    published_state = Resourcestate.query.filter_by(state="Publicado").first()
    if not published_state:
        raise RuntimeError("Seed base não criou o estado 'Publicado'.")

    now = datetime.now().replace(minute=0, second=0, microsecond=0)

    activities_data = [
        {
            "title": "Workshop de Gestão de Stress e Ansiedade nos Exames",
            "description": "Sessão prática com técnicas de respiração, organização de estudo e regulação emocional para estudantes.",
            "activity_type": "Workshop",
            "activity_datetime": now + timedelta(days=7, hours=14),
            "url": "https://alfas.test/atividades/gestao-stress-exames",
            "healtharea_title": "Saúde Mental",
        },
        {
            "title": "Caminhada e Treino Funcional ao Ar Livre",
            "description": "Atividade física de grupo orientada para promover hábitos ativos e combater o sedentarismo.",
            "activity_type": "Workshop",
            "activity_datetime": now + timedelta(days=12, hours=10),
            "url": "https://alfas.test/atividades/treino-funcional",
            "healtharea_title": "Saúde Física",
        },
        {
            "title": "Webinar: Lanches Saudáveis e Económicos para o Dia a Dia",
            "description": "Dicas simples de nutrição para preparar refeições equilibradas com pouco tempo e orçamento reduzido.",
            "activity_type": "Webinar",
            "activity_datetime": now + timedelta(days=18, hours=18),
            "url": "https://alfas.test/atividades/lanches-saudaveis",
            "healtharea_title": "Alimentação e Nutrição",
        },
        {
            "title": "Webinar sobre Higiene do Sono e Rendimento Académico",
            "description": "Como melhorar a qualidade do descanso e reduzir o impacto dos ecrãs antes de dormir.",
            "activity_type": "Webinar",
            "activity_datetime": now + timedelta(days=25, hours=16),
            "url": "https://alfas.test/atividades/higiene-do-sono",
            "healtharea_title": "Sono",
        },
    ]

    for item in activities_data:
        if Activity.query.filter_by(title=item["title"]).first():
            continue

        healtharea = Healtharea.query.filter_by(title=item["healtharea_title"]).first()
        if not healtharea:
            continue

        db.session.add(
            Activity(
                title=item["title"],
                description=item["description"],
                activity_type=item["activity_type"],
                activity_datetime=item["activity_datetime"],
                url=item["url"],
                healtharea_id=healtharea.id,
                resourcestate_id=published_state.id,
            )
        )