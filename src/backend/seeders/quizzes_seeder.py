from db import db
from models import Resource, Quiz, Quiztype, Qastate, Question, Answer


def seed_quizzes_and_questions():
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

    quiztype_ids = {quiztype.type: quiztype.id for quiztype in Quiztype.query.all()}

    published_qastate = Qastate.query.filter_by(state="Publicado").first()

    for item in quizzes_data:
        resource = Resource.query.filter_by(name=item["resource_name"]).first()
        for quiz_name, quiz_description in item["quizzes"]:
            quiztype_id = quiztype_ids[quiz_name]
            existing_quiz = Quiz.query.filter_by(
                resource_id=resource.id, quiztype_id=quiztype_id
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
                    (
                        "Variar os alimentos e respeitar as necessidades nutricionais",
                        True,
                    ),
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

    published_qastate = Qastate.query.filter_by(state="Publicado").first()

    for resource_name, questions in questions_data.items():
        resource = Resource.query.filter_by(name=resource_name).first()
        quizzes = Quiz.query.filter_by(resource_id=resource.id).all()
        for quiz in quizzes:
            for question_data in questions:
                question = Question.query.filter_by(
                    quiz_id=quiz.id, title=question_data["title"]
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
                        question_id=question.id, answer=answer_text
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
