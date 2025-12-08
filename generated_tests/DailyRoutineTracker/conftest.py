import pytest
from datetime import time
from main import app
from src.models import db, Routine

@pytest.fixture(scope='module')
def test_app():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SERVER_NAME'] = 'localhost'  # Required for url_for() in tests
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Suppress warning
    with app.app_context():
        db.init_app(app)
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture(scope='module')
def test_client(test_app):
    return test_app.test_client()

@pytest.fixture(scope='function')
def init_database(test_app):
    routine = Routine(name='Test Routine', time=time(8, 0), frequency='Weekly', category='Test')
    db.session.add(routine)
    db.session.commit()
    yield db
    db.session.remove()
    db.drop_all()