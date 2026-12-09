from datetime import datetime, timedelta
from db import db
from models import (
    User,
    Resource,
    Quiz,
    Quiztype,
    QuizUser,
    ResourceUser,
    Resourcelevel,
    ResourcelevelUser,
)


def seed_progress():
    quiztype_ids = {quiztype.type: quiztype.id for quiztype in Quiztype.query.all()}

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
            resource = Resource.query.filter_by(name=resource_name).first()
            diagnostic_grade, final_grade = grades
            quizzes = Quiz.query.filter_by(resource_id=resource.id).all()
            for quiz in quizzes:
                if quiz.quiztype_id == quiztype_ids["Diagnóstico"]:
                    grade = diagnostic_grade
                elif quiz.quiztype_id == quiztype_ids["Final"]:
                    grade = final_grade
                else:
                    continue
                existing_result = QuizUser.query.filter_by(
                    user_id=user.id, quiz_id=quiz.id
                ).first()
                if not existing_result:
                    db.session.add(
                        QuizUser(user_id=user.id, quiz_id=quiz.id, grade=grade)
                    )

    db.session.flush()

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
            resource = Resource.query.filter_by(name=resource_name).first()
            started_at = None
            completed_at = None
            certificate_code = None
            completed = False
            final_grade = quiz_results[email][resource_name][1]
            if status != "not_started":
                started_at = base_date - timedelta(days=10)
            if status == "completed" and final_grade >= 85:
                completed = True
                completed_at = base_date - timedelta(days=2)
                certificate_code = f"ALFAS-{user.id}-{resource.id}"
            existing_resource_user = ResourceUser.query.filter_by(
                user_id=user.id, resource_id=resource.id
            ).first()
            if not existing_resource_user:
                resource_user = ResourceUser(
                    user_id=user.id,
                    resource_id=resource.id,
                    favorite=resource.id % 2 == 0,
                    started_at=started_at,
                    completed=completed,
                    completed_at=completed_at,
                    certificate_code=certificate_code,
                )
                db.session.add(resource_user)
            levels = (
                Resourcelevel.query.filter_by(resource_id=resource.id)
                .order_by(Resourcelevel.level)
                .all()
            )
            for level, progress in zip(levels, level_progress):
                existing_level_user = ResourcelevelUser.query.filter_by(
                    user_id=user.id, resourcelevel_id=level.id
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
