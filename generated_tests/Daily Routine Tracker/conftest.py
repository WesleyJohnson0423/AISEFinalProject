
import pytest
from main import app, db

@pytest.fixture(scope='module')
def test_client():
    # Create a Flask test client
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

@pytest.fixture(scope='function')
def init_database():
    # Initialize the database
    db.create_all()
    yield
    db.session.remove()
    db.drop_all()
