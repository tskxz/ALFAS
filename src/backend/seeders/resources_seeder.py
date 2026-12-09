from db import db
from models import Healtharea, Resourcetype, Resourcestate, Resource, Resourcelevel


def seed_resources():
    resources = [
        {
            "name": "Gerir a Ansiedade",
            "description": "Workshop sobre identificação e gestão da ansiedade.",
            "healtharea": "Saúde Mental",
            "type": "Workshop",
            "levels": [
                (
                    "Compreender a Ansiedade",
                    "Introdução aos conceitos de ansiedade e aos seus sintomas.",
                ),
                (
                    "Estratégias de Gestão",
                    "Técnicas e estratégias para lidar com a ansiedade.",
                ),
            ],
        },
        {
            "name": "Introdução à Saúde Mental",
            "description": "Webinar sobre a importância da saúde mental.",
            "healtharea": "Saúde Mental",
            "type": "Webinar",
            "levels": [
                ("O que é Saúde Mental", "Conceitos fundamentais de saúde mental."),
                (
                    "Promover o Bem-estar",
                    "Hábitos que contribuem para o bem-estar psicológico.",
                ),
            ],
        },
        {
            "name": "Alimentação Equilibrada",
            "description": "Artigo sobre princípios de uma alimentação saudável.",
            "healtharea": "Alimentação e Nutrição",
            "type": "Artigo",
            "levels": [
                ("Nutrientes Essenciais", "Conhecer os principais nutrientes."),
                (
                    "Construir uma Alimentação Equilibrada",
                    "Aplicar princípios de alimentação saudável.",
                ),
            ],
        },
        {
            "name": "A Importância do Sono",
            "description": "Artigo sobre os benefícios do sono e hábitos de descanso.",
            "healtharea": "Sono",
            "type": "Artigo",
            "levels": [
                ("Conhecer o Sono", "Compreender a importância do sono."),
                (
                    "Higiene do Sono",
                    "Conhecer hábitos que melhoram a qualidade do sono.",
                ),
            ],
        },
        {
            "name": "Atividade Física e Bem-estar",
            "description": "Curso introdutório sobre atividade física e saúde.",
            "healtharea": "Saúde Física",
            "type": "Curso",
            "levels": [
                (
                    "Benefícios da Atividade Física",
                    "Conhecer os benefícios do exercício físico.",
                ),
                (
                    "Criar uma Rotina Ativa",
                    "Aprender a integrar atividade física no quotidiano.",
                ),
            ],
        },
        {
            "name": "Prevenção de Dependências",
            "description": "Webinar sobre prevenção de comportamentos aditivos.",
            "healtharea": "Dependências",
            "type": "Webinar",
            "levels": [
                (
                    "Compreender as Dependências",
                    "Identificar diferentes comportamentos aditivos.",
                ),
                (
                    "Prevenção e Apoio",
                    "Conhecer estratégias de prevenção e procura de apoio.",
                ),
            ],
        },
    ]

    published_state = Resourcestate.query.filter_by(state="Publicado").first()

    for resource_data in resources:
        resource = Resource.query.filter_by(name=resource_data["name"]).first()
        if not resource:
            healtharea = Healtharea.query.filter_by(
                title=resource_data["healtharea"]
            ).first()
            resource_type = Resourcetype.query.filter_by(
                type=resource_data["type"]
            ).first()
            resource = Resource(
                name=resource_data["name"],
                description=resource_data["description"],
                healtharea_id=healtharea.id,
                resourcetype_id=resource_type.id,
                resourcestate_id=published_state.id,
            )
            db.session.add(resource)
            db.session.flush()
        for level_number, level_data in enumerate(resource_data["levels"], start=1):
            level_title, level_description = level_data
            if not Resourcelevel.query.filter_by(
                resource_id=resource.id, level=level_number
            ).first():
                db.session.add(
                    Resourcelevel(
                        level=level_number,
                        title=level_title,
                        description=level_description,
                        resource_id=resource.id,
                        resourcestate_id=published_state.id,
                    )
                )
