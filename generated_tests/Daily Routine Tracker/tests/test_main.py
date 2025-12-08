import pytest
from flask import url_for
from src.main import app, db, Routine

@pytest.fixture
def test_client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()

@pytest.fixture
def init_database():
    db.create_all()
    yield db
    db.drop_all()

class TestMain:
    def test_index_page(self, test_client, init_database):
        response = test_client.get(url_for('index'))
        assert response.status_code == 200
        assert b'Daily Routine Tracker' in response.data

    def test_add_routine(self, test_client, init_database):
        data = {
            'name': 'Morning Run',
            'time': '07:00',
            'frequency': 'Daily',
            'category': 'Exercise'
        }
        response = test_client.post(url_for('add_routine'), data=data, follow_redirects=True)
        assert response.status_code == 200
        assert b'Routine added successfully!' in response.data
        routines = Routine.query.all()
        assert len(routines) == 1
        assert routines[0].name == 'Morning Run'

    def test_add_routine_invalid_time(self, test_client, init_database):
        data = {
            'name': 'Morning Run',
            'time': '25:00',
            'frequency': 'Daily',
            'category': 'Exercise'
        }
        response = test_client.post(url_for('add_routine'), data=data, follow_redirects=True)
        assert response.status_code == 200
        assert b'Invalid time format. Please use HH:MM.' in response.data

    def test_edit_routine(self, test_client, init_database):
        routine = Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')
        db.session.add(routine)
        db.session.commit()

        data = {
            'name': 'Evening Run',
            'time': '18:00',
            'frequency': 'Daily',
            'category': 'Exercise'
        }
        response = test_client.post(url_for('edit_routine', routine_id=routine.id), data=data, follow_redirects=True)
        assert response.status_code == 200
        assert b'Routine updated successfully!' in response.data
        updated_routine = Routine.query.get(routine.id)
        assert updated_routine.name == 'Evening Run'

    def test_delete_routine(self, test_client, init_database):
        routine = Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')
        db.session.add(routine)
        db.session.commit()

        response = test_client.get(url_for('delete_routine', routine_id=routine.id), follow_redirects=True)
        assert response.status_code == 200
        assert b'Routine deleted successfully!' in response.data
        routines = Routine.query.all()
        assert len(routines) == 0
