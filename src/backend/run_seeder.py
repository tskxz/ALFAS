from app import app
from db import db

from seeders.base_seeder import seed_base_data
from seeders.users_seeder import seed_users
from seeders.resources_seeder import seed_resources
from seeders.quizzes_seeder import seed_quizzes_and_questions
from seeders.progress_seeder import seed_progress
from seeders.activities_seeder import seed_activities
from seeders.news_seeder import seed_news


def run_seed():
    print("Starting database seed...")

    with app.app_context():
        try:
            seed_base_data()
            seed_users()
            seed_resources()
            seed_quizzes_and_questions()
            seed_progress()
            seed_activities()
            seed_news()

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

    print("Base data inserted successfully!")
    print("Seed completed!")


if __name__ == "__main__":
    run_seed()