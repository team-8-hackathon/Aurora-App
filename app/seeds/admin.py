from app.models import db, Admin
from sqlalchemy.sql import text


#add demo admin
def seed_admin():
    demo = Admin(username="demolition", password="password")
    db.session.add(demo)
    db.session.commit()

def unseed_admin():
    db.session.execute(text("DELETE FROM admins"))
        
    db.session.commit()