
import pytest
from src.models import db, Routine

@pytest.fixture

def setup_database():
    # Setup an in-memory SQLite database
    db.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    db.create_all()
    yield
    db.drop_all()


def test_routine_model(setup_database):
    # Test routine creation
    new_routine = Routine(name='Test Routine', time='12:00', frequency='Weekly', category='Test')
    db.session.add(new_routine)
    db.session.commit()

    routine = Routine.query.first()
    assert routine.name == 'Test Routine'
    assert routine.frequency == 'Weekly'
    assert routine.category == 'Test'


def test_routine_deletion(setup_database):
    new_routine = Routine(name='To Be Deleted', time='14:00', frequency='Monthly', category='Delete Test')
    db.session.add(new_routine)
    db.session.commit()

    # Test routine deletion
    db.session.delete(new_routine)
    db.session.commit()
    assert Routine.query.get(new_routine.id) is None
