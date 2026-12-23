from app.models import db, Topic
from sqlalchemy.sql import text

#add topic tabs
def seed_topics():
    topics =[Topic(
        topic="Emotional Wellness 101",
        color="#ffe27a"
        ),
        Topic(
        topic="Mental Self-Care",
        color="#ec9fb8"
        ),
        Topic(
        topic="Relationship Wellness",
        color="#9acfb1"
        ),
        Topic(
        topic="Workplace Wellness",
        color="#f4a182"
        )
        ]
    db.session.add_all(topics)
    db.session.commit()

def unseed_topics():
    db.session.execute(text("DELETE FROM topics"))
        
    db.session.commit()