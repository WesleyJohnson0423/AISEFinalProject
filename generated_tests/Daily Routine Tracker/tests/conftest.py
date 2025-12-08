import pytest
from src.main import app, db

@pytest.fixture(scope='session')
def app_context():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        yield

@pytest.fixture(autouse=True)
def clean_db(app_context):
    db.create_all()
    yield
    db.session.remove()
    db.drop_all()
