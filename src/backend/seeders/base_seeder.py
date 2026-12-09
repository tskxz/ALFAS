from db import db
from models import (
    Role,
    Gender,
    Schoolyear,
    Userstate,
    Resourcestate,
    Resourcetype,
    Quiztype,
    Qastate,
    Healtharea,
    Contenttype,
)


def seed_base_data():
    roles = ["Administrator", "Content Manager", "Registado"]

    for role_name in roles:
        if not Role.query.filter_by(name=role_name).first():
            db.session.add(Role(name=role_name))

    genders = ["Feminino", "Masculino", "Outro"]

    for gender_name in genders:
        if not Gender.query.filter_by(gender=gender_name).first():
            db.session.add(Gender(gender=gender_name))

    schoolyears = [
        "1.º ano",
        "2.º ano",
        "3.º ano",
        "4.º ano",
        "5.º ano",
        "6.º ano",
        "7.º ano",
        "8.º ano",
        "9.º ano",
        "10.º ano",
        "11.º ano",
        "12.º ano",
        "Licenciatura",
        "Mestrado",
        "CTeSP",
    ]

    for schoolyear_name in schoolyears:
        if not Schoolyear.query.filter_by(schoolyear=schoolyear_name).first():
            db.session.add(Schoolyear(schoolyear=schoolyear_name))

    userstates = ["Ativo", "Pendente", "Inativo"]

    for state_name in userstates:
        if not Userstate.query.filter_by(state=state_name).first():
            db.session.add(Userstate(state=state_name))

    resourcestates = ["Publicado", "Rascunho", "Arquivado"]

    for state_name in resourcestates:
        if not Resourcestate.query.filter_by(state=state_name).first():
            db.session.add(Resourcestate(state=state_name))

    resourcetypes = ["Workshop", "Webinar", "Artigo", "Vídeo", "Curso"]

    for type_name in resourcetypes:
        if not Resourcetype.query.filter_by(type=type_name).first():
            db.session.add(Resourcetype(type=type_name))

    quiztypes = ["Diagnóstico", "Avaliação", "Final"]

    for type_name in quiztypes:
        if not Quiztype.query.filter_by(type=type_name).first():
            db.session.add(Quiztype(type=type_name))

    qastates = ["Publicado", "Rascunho"]

    for state_name in qastates:
        if not Qastate.query.filter_by(state=state_name).first():
            db.session.add(Qastate(state=state_name))

    healthareas = [
        {
            "title": "Saúde Mental",
            "subtitle": "Bem-estar psicológico e emocional",
            "description": "Informação sobre saúde mental, gestão emocional, ansiedade e stress.",
            "icon": "brain",
        },
        {
            "title": "Saúde Física",
            "subtitle": "Cuidados com o corpo e atividade física",
            "description": "Informação sobre exercício físico, prevenção e hábitos saudáveis.",
            "icon": "heart-pulse",
        },
        {
            "title": "Alimentação e Nutrição",
            "subtitle": "Uma alimentação equilibrada",
            "description": "Conteúdos sobre nutrição, alimentação saudável e hábitos alimentares.",
            "icon": "apple",
        },
        {
            "title": "Sexualidade",
            "subtitle": "Educação e saúde sexual",
            "description": "Informação sobre saúde sexual, prevenção e relações saudáveis.",
            "icon": "users",
        },
        {
            "title": "Sono",
            "subtitle": "A importância de descansar",
            "description": "Conteúdos sobre higiene do sono, descanso e qualidade de vida.",
            "icon": "moon",
        },
        {
            "title": "Dependências",
            "subtitle": "Prevenção e comportamentos de risco",
            "description": "Informação sobre dependências e prevenção de comportamentos aditivos.",
            "icon": "shield-check",
        },
    ]

    published_state = Resourcestate.query.filter_by(state="Publicado").first()

    for area in healthareas:
        if not Healtharea.query.filter_by(title=area["title"]).first():
            db.session.add(
                Healtharea(
                    title=area["title"],
                    subtitle=area["subtitle"],
                    description=area["description"],
                    icon=area["icon"],
                    resourcestate_id=published_state.id,
                )
            )

    contenttypes = ["Artigo", "Vídeo", "Infográfico", "PDF"]

    for type_name in contenttypes:
        if not Contenttype.query.filter_by(type=type_name).first():
            db.session.add(Contenttype(type=type_name))
