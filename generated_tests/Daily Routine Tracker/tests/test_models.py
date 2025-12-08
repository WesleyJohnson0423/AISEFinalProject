import pytest
from src.models import Routine, db

@pytest.fixture
def init_database():
    db.create_all()
    yield db
    db.drop_all()

class TestRoutineModel:
    def test_create_routine(self, init_database):
        routine = Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')
        db.session.add(routine)
        db.session.commit()
        result = Routine.query.all()
        assert len(result) == 1
        assert result[0].name == 'Morning Run'

    def test_routine_repr(self, init_database):
        routine = Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')
        assert repr(routine) == '<Routine Morning Run>'
