from app.models import Topic

#add topic tabs
def topics():
    return [Topic(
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
