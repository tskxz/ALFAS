from datetime import date, datetime, timedelta

from werkzeug.security import generate_password_hash

from db import db
from models import (
    User,
    Role,
    RoleUser,
    Gender,
    Schoolyear,
    Userstate,
    Healtharea,
    Resourcetype,
    Resourcestate,
    Resource,
    Resourcelevel,
    Quiz,
    Question,
    Answer,
    QuizUser,
    Quiztype,
    Qastate,
    ResourceUser,
    ResourcelevelUser,
    Activity,
    Content,
    Contenttype,
    News,
)

from app import app


def seed_database():
    print("Starting database seed...")

    # =========================
    # ROLES
    # =========================
    roles = ["Administrator", "Content Manager", "Registado"]

    for role_name in roles:
        if not Role.query.filter_by(name=role_name).first():
            db.session.add(Role(name=role_name))

    # =========================
    # GENDERS
    # =========================
    genders = ["Feminino", "Masculino", "Outro"]

    for gender_name in genders:
        if not Gender.query.filter_by(gender=gender_name).first():
            db.session.add(Gender(gender=gender_name))

    # =========================
    # SCHOOL YEARS
    # =========================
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

    # =========================
    # USER STATES
    # =========================
    userstates = ["Ativo", "Pendente", "Inativo"]

    for state_name in userstates:
        if not Userstate.query.filter_by(state=state_name).first():
            db.session.add(Userstate(state=state_name))

    # =========================
    # RESOURCE STATES
    # =========================
    resourcestates = ["Publicado", "Rascunho", "Arquivado"]

    for state_name in resourcestates:
        if not Resourcestate.query.filter_by(state=state_name).first():
            db.session.add(Resourcestate(state=state_name))

    # =========================
    # RESOURCE TYPES
    # =========================
    resourcetypes = ["Workshop", "Webinar", "Artigo", "Vídeo", "Curso"]

    for type_name in resourcetypes:
        if not Resourcetype.query.filter_by(type=type_name).first():
            db.session.add(Resourcetype(type=type_name))

    # =========================
    # QUIZ TYPES
    # =========================
    quiztypes = ["Diagnóstico", "Avaliação", "Final"]

    for type_name in quiztypes:
        if not Quiztype.query.filter_by(type=type_name).first():
            db.session.add(Quiztype(type=type_name))

    # =========================
    # QA STATES
    # =========================
    qastates = ["Publicado", "Rascunho"]

    for state_name in qastates:
        if not Qastate.query.filter_by(state=state_name).first():
            db.session.add(Qastate(state=state_name))

    # =========================
    # HEALTH AREAS
    # =========================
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

    # =========================
    # TEST USERS
    # =========================
    test_users = [
        {
            "name": "Admin ALFAS",
            "email": "admin@alfas.test",
            "gender": "Outro",
            "schoolyear": "Licenciatura",
            "birth_date": date(1995, 5, 10),
            "role": "Administrator",
            "password": "Admin123!",
        },
        {
            "name": "Gestor ALFAS",
            "email": "gestor@alfas.test",
            "gender": "Outro",
            "schoolyear": "Licenciatura",
            "birth_date": date(1990, 8, 15),
            "role": "Content Manager",
            "password": "Gestor123!",
        },
        {
            "name": "Ana Silva",
            "email": "ana@alfas.test",
            "gender": "Feminino",
            "schoolyear": "12.º ano",
            "birth_date": date(2005, 3, 20),
            "role": "Registado",
            "password": "Ana123!",
        },
        {
            "name": "João Costa",
            "email": "joao@alfas.test",
            "gender": "Masculino",
            "schoolyear": "Licenciatura",
            "birth_date": date(2002, 7, 12),
            "role": "Registado",
            "password": "Joao123!",
        },
        {
            "name": "Maria Santos",
            "email": "maria@alfas.test",
            "gender": "Feminino",
            "schoolyear": "Mestrado",
            "birth_date": date(1998, 11, 5),
            "role": "Registado",
            "password": "Maria123!",
        },
    ]

    active_state = Userstate.query.filter_by(state="Ativo").first()

    for user_data in test_users:
        user = User.query.filter_by(email=user_data["email"]).first()

        if not user:
            gender = Gender.query.filter_by(
                gender=user_data["gender"]
            ).first()

            schoolyear = Schoolyear.query.filter_by(
                schoolyear=user_data["schoolyear"]
            ).first()

            user = User(
                name=user_data["name"],
                gender_id=gender.id,
                schoolyear_id=schoolyear.id,
                birth_date=user_data["birth_date"],
                email=user_data["email"],
                password=generate_password_hash(
                    user_data["password"],
                    method="scrypt",
                ),
                userstate_id=active_state.id,
                parental_consent=False,
            )

            db.session.add(user)
            db.session.flush()

        role = Role.query.filter_by(name=user_data["role"]).first()

        if not RoleUser.query.filter_by(
            user_id=user.id,
            role_id=role.id,
        ).first():
            db.session.add(
                RoleUser(
                    user_id=user.id,
                    role_id=role.id,
                )
            )

    # =========================
    # RESOURCES
    # =========================
    resources = [
        {
            "name": "Gerir a Ansiedade",
            "description": "Workshop sobre identificação e gestão da ansiedade.",
            "healtharea": "Saúde Mental",
            "type": "Workshop",
            "levels": [
                ("Compreender a Ansiedade", "Introdução aos conceitos de ansiedade e aos seus sintomas."),
                ("Estratégias de Gestão", "Técnicas e estratégias para lidar com a ansiedade."),
            ],
        },
        {
            "name": "Introdução à Saúde Mental",
            "description": "Webinar sobre a importância da saúde mental.",
            "healtharea": "Saúde Mental",
            "type": "Webinar",
            "levels": [
                ("O que é Saúde Mental", "Conceitos fundamentais de saúde mental."),
                ("Promover o Bem-estar", "Hábitos que contribuem para o bem-estar psicológico."),
            ],
        },
        {
            "name": "Alimentação Equilibrada",
            "description": "Artigo sobre princípios de uma alimentação saudável.",
            "healtharea": "Alimentação e Nutrição",
            "type": "Artigo",
            "levels": [
                ("Nutrientes Essenciais", "Conhecer os principais nutrientes."),
                ("Construir uma Alimentação Equilibrada", "Aplicar princípios de alimentação saudável."),
            ],
        },
        {
            "name": "A Importância do Sono",
            "description": "Artigo sobre os benefícios do sono e hábitos de descanso.",
            "healtharea": "Sono",
            "type": "Artigo",
            "levels": [
                ("Conhecer o Sono", "Compreender a importância do sono."),
                ("Higiene do Sono", "Conhecer hábitos que melhoram a qualidade do sono."),
            ],
        },
        {
            "name": "Atividade Física e Bem-estar",
            "description": "Curso introdutório sobre atividade física e saúde.",
            "healtharea": "Saúde Física",
            "type": "Curso",
            "levels": [
                ("Benefícios da Atividade Física", "Conhecer os benefícios do exercício físico."),
                ("Criar uma Rotina Ativa", "Aprender a integrar atividade física no quotidiano."),
            ],
        },
        {
            "name": "Prevenção de Dependências",
            "description": "Webinar sobre prevenção de comportamentos aditivos.",
            "healtharea": "Dependências",
            "type": "Webinar",
            "levels": [
                ("Compreender as Dependências", "Identificar diferentes comportamentos aditivos."),
                ("Prevenção e Apoio", "Conhecer estratégias de prevenção e procura de apoio."),
            ],
        },
    ]

    published_state = Resourcestate.query.filter_by(state="Publicado").first()

    for resource_data in resources:
        resource = Resource.query.filter_by(
            name=resource_data["name"]
        ).first()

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

        for level_number, level_data in enumerate(
            resource_data["levels"], start=1
        ):
            level_title, level_description = level_data

            if not Resourcelevel.query.filter_by(
                resource_id=resource.id,
                level=level_number,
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

    # ==================================================
    # QUIZZES
    # ==================================================
    quizzes_data = [
        {
            "resource_name": "Gerir a Ansiedade",
            "quizzes": [
                ("Diagnóstico", "Avaliação inicial sobre ansiedade"),
                ("Final", "Avaliação final sobre ansiedade"),
            ],
        },
        {
            "resource_name": "Introdução à Saúde Mental",
            "quizzes": [
                ("Diagnóstico", "Avaliação inicial sobre saúde mental"),
                ("Final", "Avaliação final sobre saúde mental"),
            ],
        },
        {
            "resource_name": "Alimentação Equilibrada",
            "quizzes": [
                ("Diagnóstico", "Avaliação inicial sobre alimentação"),
                ("Final", "Avaliação final sobre alimentação"),
            ],
        },
        {
            "resource_name": "A Importância do Sono",
            "quizzes": [
                ("Diagnóstico", "Avaliação inicial sobre sono"),
                ("Final", "Avaliação final sobre sono"),
            ],
        },
        {
            "resource_name": "Atividade Física e Bem-estar",
            "quizzes": [
                ("Diagnóstico", "Avaliação inicial sobre atividade física"),
                ("Final", "Avaliação final sobre atividade física"),
            ],
        },
        {
            "resource_name": "Prevenção de Dependências",
            "quizzes": [
                ("Diagnóstico", "Avaliação inicial sobre dependências"),
                ("Final", "Avaliação final sobre dependências"),
            ],
        },
    ]

    quiztype_ids = {
        quiztype.type: quiztype.id
        for quiztype in Quiztype.query.all()
    }

    published_qastate = Qastate.query.filter_by(state="Publicado").first()

    for item in quizzes_data:
        resource = Resource.query.filter_by(
            name=item["resource_name"]
        ).first()

        for quiz_name, quiz_description in item["quizzes"]:
            quiztype_id = quiztype_ids[quiz_name]

            existing_quiz = Quiz.query.filter_by(
                resource_id=resource.id,
                quiztype_id=quiztype_id,
            ).first()

            if not existing_quiz:
                quiz = Quiz(
                    name=quiz_name,
                    description=quiz_description,
                    resource_id=resource.id,
                    quiztype_id=quiztype_id,
                    qastate_id=published_qastate.id,
                )
                db.session.add(quiz)

    db.session.flush()

    # ==================================================
    # QUESTIONS AND ANSWERS
    # ==================================================

    questions_data = {
        "Gerir a Ansiedade": [
            {
                "title": "Qual destas situações pode ser um sintoma de ansiedade?",
                "answers": [
                    ("Dificuldade em relaxar", True),
                    ("Melhoria da concentração", False),
                    ("Aumento permanente da energia", False),
                    ("Ausência de preocupações", False),
                ],
            },
            {
                "title": "Qual destas estratégias pode ajudar a gerir a ansiedade?",
                "answers": [
                    ("Evitar todas as situações sociais", False),
                    ("Praticar exercícios de respiração", True),
                    ("Ignorar constantemente as emoções", False),
                    ("Dormir menos horas", False),
                ],
            },
            {
                "title": "Quando a ansiedade interfere significativamente com o quotidiano, o que devemos fazer?",
                "answers": [
                    ("Ignorar os sintomas", False),
                    ("Evitar procurar ajuda", False),
                    ("Procurar apoio de um profissional de saúde", True),
                    ("Isolar-nos de outras pessoas", False),
                ],
            },
        ],
        "Introdução à Saúde Mental": [
            {
                "title": "O que significa ter saúde mental?",
                "answers": [
                    ("Nunca sentir emoções negativas", False),
                    ("Ter bem-estar psicológico e emocional", True),
                    ("Nunca sentir stress", False),
                    ("Não precisar de apoio de outras pessoas", False),
                ],
            },
            {
                "title": "Qual destes hábitos pode contribuir para o bem-estar mental?",
                "answers": [
                    ("Manter relações sociais saudáveis", True),
                    ("Evitar qualquer atividade física", False),
                    ("Dormir poucas horas", False),
                    ("Ignorar as próprias emoções", False),
                ],
            },
            {
                "title": "A quem podemos recorrer quando precisamos de apoio psicológico?",
                "answers": [
                    ("Apenas às redes sociais", False),
                    ("A ninguém", False),
                    ("A um profissional de saúde mental", True),
                    ("A qualquer pessoa sem formação", False),
                ],
            },
        ],
        "Alimentação Equilibrada": [
            {
                "title": "Qual destes alimentos é uma fonte de proteína?",
                "answers": [
                    ("Ovos", True),
                    ("Açúcar", False),
                    ("Refrigerantes", False),
                    ("Óleo alimentar", False),
                ],
            },
            {
                "title": "Qual é a vantagem de consumir fruta e vegetais regularmente?",
                "answers": [
                    ("Substituem todas as outras refeições", False),
                    ("Fornecem vitaminas, minerais e fibra", True),
                    ("Eliminam a necessidade de beber água", False),
                    ("Impedem todas as doenças", False),
                ],
            },
            {
                "title": "O que caracteriza uma alimentação equilibrada?",
                "answers": [
                    ("Consumir apenas proteínas", False),
                    ("Eliminar todos os hidratos de carbono", False),
                    ("Variar os alimentos e respeitar as necessidades nutricionais", True),
                    ("Comer sempre os mesmos alimentos", False),
                ],
            },
        ],
        "A Importância do Sono": [
            {
                "title": "Qual é uma das principais funções do sono?",
                "answers": [
                    ("Reduzir permanentemente a necessidade de alimentação", False),
                    ("Permitir a recuperação física e mental", True),
                    ("Eliminar a necessidade de exercício", False),
                    ("Impedir qualquer situação de stress", False),
                ],
            },
            {
                "title": "Qual destes hábitos favorece uma boa higiene do sono?",
                "answers": [
                    ("Manter horários regulares de sono", True),
                    ("Consumir cafeína antes de dormir", False),
                    ("Utilizar ecrãs até adormecer", False),
                    ("Alterar constantemente a hora de deitar", False),
                ],
            },
            {
                "title": "O que pode acontecer quando dormimos regularmente poucas horas?",
                "answers": [
                    ("Melhoria da memória", False),
                    ("Aumento garantido da concentração", False),
                    ("Dificuldades de atenção e concentração", True),
                    ("Desaparecimento do cansaço", False),
                ],
            },
        ],
        "Atividade Física e Bem-estar": [
            {
                "title": "Qual é um benefício da atividade física regular?",
                "answers": [
                    ("Melhoria da saúde cardiovascular", True),
                    ("Eliminação da necessidade de descanso", False),
                    ("Prevenção garantida de todas as doenças", False),
                    ("Redução permanente da necessidade de alimentação", False),
                ],
            },
            {
                "title": "Qual destas atividades representa exercício físico?",
                "answers": [
                    ("Ver televisão", False),
                    ("Caminhar regularmente", True),
                    ("Estar sentado durante várias horas", False),
                    ("Utilizar o telemóvel", False),
                ],
            },
            {
                "title": "Porque é importante adaptar o exercício às nossas capacidades?",
                "answers": [
                    ("Para evitar qualquer tipo de esforço", False),
                    ("Para garantir resultados imediatos", False),
                    ("Para praticar atividade física de forma adequada e segura", True),
                    ("Para dispensar períodos de recuperação", False),
                ],
            },
        ],
        "Prevenção de Dependências": [
            {
                "title": "O que caracteriza uma dependência?",
                "answers": [
                    ("Um comportamento sempre voluntário e controlado", False),
                    ("Uma dificuldade em controlar o consumo ou comportamento", True),
                    ("Uma atividade física regular", False),
                    ("Uma preferência alimentar", False),
                ],
            },
            {
                "title": "Qual destas atitudes pode ajudar a prevenir comportamentos aditivos?",
                "answers": [
                    ("Procurar informação e desenvolver hábitos saudáveis", True),
                    ("Ignorar os riscos associados aos consumos", False),
                    ("Experimentar substâncias sem conhecer os efeitos", False),
                    ("Evitar conversar sobre o assunto", False),
                ],
            },
            {
                "title": "O que devemos fazer quando identificamos sinais de dependência?",
                "answers": [
                    ("Esconder sempre a situação", False),
                    ("Ignorar o problema", False),
                    ("Procurar apoio especializado", True),
                    ("Aumentar o comportamento de risco", False),
                ],
            },
        ],
    }

    published_qastate = Qastate.query.filter_by(
        state="Publicado"
    ).first()

    for resource_name, questions in questions_data.items():
        resource = Resource.query.filter_by(
            name=resource_name
        ).first()

        quizzes = Quiz.query.filter_by(
            resource_id=resource.id
        ).all()

        for quiz in quizzes:
            for question_data in questions:
                question = Question.query.filter_by(
                    quiz_id=quiz.id,
                    title=question_data["title"],
                ).first()

                if not question:
                    question = Question(
                        title=question_data["title"],
                        quiz_id=quiz.id,
                        qastate_id=published_qastate.id,
                    )
                    db.session.add(question)
                    db.session.flush()

                for answer_text, is_correct in question_data["answers"]:
                    existing_answer = Answer.query.filter_by(
                        question_id=question.id,
                        answer=answer_text,
                    ).first()

                    if not existing_answer:
                        db.session.add(
                            Answer(
                                answer=answer_text,
                                question_id=question.id,
                                correct=is_correct,
                                qastate_id=published_qastate.id,
                            )
                        )

    db.session.flush()

    # ==================================================
    # QUIZ USER RESULTS
    # ==================================================

    quiz_results = {
        "ana@alfas.test": {
            "Gerir a Ansiedade": (55, 90),
            "Introdução à Saúde Mental": (65, 88),
            "Alimentação Equilibrada": (70, 95),
            "A Importância do Sono": (50, 80),
            "Atividade Física e Bem-estar": (60, 90),
            "Prevenção de Dependências": (45, 85),
        },
        "joao@alfas.test": {
            "Gerir a Ansiedade": (70, 80),
            "Introdução à Saúde Mental": (60, 85),
            "Alimentação Equilibrada": (75, 90),
            "A Importância do Sono": (65, 75),
            "Atividade Física e Bem-estar": (80, 95),
            "Prevenção de Dependências": (55, 80),
        },
        "maria@alfas.test": {
            "Gerir a Ansiedade": (40, 85),
            "Introdução à Saúde Mental": (50, 90),
            "Alimentação Equilibrada": (45, 80),
            "A Importância do Sono": (60, 90),
            "Atividade Física e Bem-estar": (55, 85),
            "Prevenção de Dependências": (35, 75),
        },
    }

    for email, resources_results in quiz_results.items():
        user = User.query.filter_by(email=email).first()

        for resource_name, grades in resources_results.items():
            resource = Resource.query.filter_by(
                name=resource_name
            ).first()

            diagnostic_grade, final_grade = grades

            quizzes = Quiz.query.filter_by(
                resource_id=resource.id
            ).all()

            for quiz in quizzes:
                if quiz.quiztype_id == quiztype_ids["Diagnóstico"]:
                    grade = diagnostic_grade
                elif quiz.quiztype_id == quiztype_ids["Final"]:
                    grade = final_grade
                else:
                    continue

                existing_result = QuizUser.query.filter_by(
                    user_id=user.id,
                    quiz_id=quiz.id,
                ).first()

                if not existing_result:
                    db.session.add(
                        QuizUser(
                            user_id=user.id,
                            quiz_id=quiz.id,
                            grade=grade,
                        )
                    )

    db.session.flush()


    # ==================================================
    # RESOURCE USER PROGRESS
    # ==================================================

    resource_progress = {
        "ana@alfas.test": {
            "Gerir a Ansiedade": ("completed", [100, 100]),
            "Introdução à Saúde Mental": ("completed", [100, 100]),
            "Alimentação Equilibrada": ("in_progress", [100, 40]),
            "A Importância do Sono": ("in_progress", [50, 0]),
            "Atividade Física e Bem-estar": ("completed", [100, 100]),
            "Prevenção de Dependências": ("not_started", [0, 0]),
        },
        "joao@alfas.test": {
            "Gerir a Ansiedade": ("in_progress", [100, 50]),
            "Introdução à Saúde Mental": ("not_started", [0, 0]),
            "Alimentação Equilibrada": ("completed", [100, 100]),
            "A Importância do Sono": ("in_progress", [50, 25]),
            "Atividade Física e Bem-estar": ("not_started", [0, 0]),
            "Prevenção de Dependências": ("in_progress", [100, 50]),
        },
        "maria@alfas.test": {
            "Gerir a Ansiedade": ("completed", [100, 100]),
            "Introdução à Saúde Mental": ("in_progress", [100, 60]),
            "Alimentação Equilibrada": ("not_started", [0, 0]),
            "A Importância do Sono": ("in_progress", [100, 30]),
            "Atividade Física e Bem-estar": ("completed", [100, 100]),
            "Prevenção de Dependências": ("in_progress", [50, 0]),
        },
    }

    base_date = datetime.now()

    for email, resources_data in resource_progress.items():
        user = User.query.filter_by(email=email).first()

        for resource_name, (status, level_progress) in resources_data.items():
            resource = Resource.query.filter_by(
                name=resource_name
            ).first()

            started_at = None
            completed_at = None
            certificate_code = None
            completed = False

            # Obter a nota do questionário final
            final_grade = quiz_results[email][resource_name][1]

            if status != "not_started":
                started_at = base_date - timedelta(days=10)

            # Só conclui o recurso e atribui certificado
            # se o estado for completed e a nota final >= 85%
            if status == "completed" and final_grade >= 85:
                completed = True
                completed_at = base_date - timedelta(days=2)
                certificate_code = (
                    f"ALFAS-{user.id}-{resource.id}"
                )

            existing_resource_user = ResourceUser.query.filter_by(
                user_id=user.id,
                resource_id=resource.id,
            ).first()

            if not existing_resource_user:
                resource_user = ResourceUser(
                    user_id=user.id,
                    resource_id=resource.id,
                    favorite=(resource.id % 2 == 0),
                    started_at=started_at,
                    completed=completed,
                    completed_at=completed_at,
                    certificate_code=certificate_code,
                )
                db.session.add(resource_user)

            levels = Resourcelevel.query.filter_by(
                resource_id=resource.id
            ).order_by(Resourcelevel.level).all()

            for level, progress in zip(levels, level_progress):
                existing_level_user = ResourcelevelUser.query.filter_by(
                    user_id=user.id,
                    resourcelevel_id=level.id,
                ).first()

                if not existing_level_user:
                    db.session.add(
                        ResourcelevelUser(
                            user_id=user.id,
                            resourcelevel_id=level.id,
                            progress=progress,
                        )
                    )

    db.session.flush()

    # =========================
    # CONTENT TYPES
    # =========================
    contenttypes = ["Artigo", "Vídeo", "Infográfico", "PDF"]

    for type_name in contenttypes:
        if not Contenttype.query.filter_by(type=type_name).first():
            db.session.add(Contenttype(type=type_name))

    db.session.commit()

    print("Base data inserted successfully!")

    print("Seed completed!")


if __name__ == "__main__":
    with app.app_context():
        seed_database()