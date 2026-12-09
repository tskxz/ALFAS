from datetime import date
from werkzeug.security import generate_password_hash
from db import db
from models import User, Role, RoleUser, Gender, Schoolyear, Userstate


def seed_users():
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
            gender = Gender.query.filter_by(gender=user_data["gender"]).first()
            schoolyear = Schoolyear.query.filter_by(
                schoolyear=user_data["schoolyear"]
            ).first()
            user = User(
                name=user_data["name"],
                gender_id=gender.id,
                schoolyear_id=schoolyear.id,
                birth_date=user_data["birth_date"],
                email=user_data["email"],
                password=generate_password_hash(user_data["password"], method="scrypt"),
                userstate_id=active_state.id,
                parental_consent=False,
            )
            db.session.add(user)
            db.session.flush()
        role = Role.query.filter_by(name=user_data["role"]).first()
        if not RoleUser.query.filter_by(user_id=user.id, role_id=role.id).first():
            db.session.add(RoleUser(user_id=user.id, role_id=role.id))
