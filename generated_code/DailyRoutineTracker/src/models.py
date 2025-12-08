from flask_sqlalchemy import SQLAlchemy
from datetime import time as time_class

db = SQLAlchemy()

class Routine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    time = db.Column(db.Time, nullable=False)
    frequency = db.Column(db.String(50), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    completion_history = db.Column(db.String(500), nullable=True)

    def __repr__(self):
        return f'<Routine {self.name}>'

def init_db(db_instance):
    db_instance.create_all()
