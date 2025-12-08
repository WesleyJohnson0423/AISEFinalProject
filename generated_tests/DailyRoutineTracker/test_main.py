import pytest
from flask import url_for
from datetime import time
from src.models import Routine, db
from main import app

@pytest.fixture(scope='module')
def test_client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SERVER_NAME'] = 'localhost'  # Required for url_for() in tests
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Suppress warning
    with app.test_client() as client:
        with app.app_context():
            db.init_app(app)
            db.create_all()
            yield client
            db.drop_all()


def test_index_page(test_client):
    response = test_client.get(url_for('index'))
    assert response.status_code == 200
    assert b'Daily Routine Tracker' in response.data


def test_add_routine_get(test_client):
    response = test_client.get(url_for('add_routine'))
    assert response.status_code == 200
    assert b'Add New Routine' in response.data


def test_add_routine_post(test_client):
    response = test_client.post(url_for('add_routine'), data={
        'name': 'Morning Exercise',
        'time': '06:30',
        'frequency': 'Daily',
        'category': 'Health'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Routine added successfully!' in response.data
    assert b'Morning Exercise' in response.data


def test_edit_routine_get(test_client):
    routine = Routine(name='Morning Meditation', time=time(7, 0), frequency='Daily', category='Wellness')
    db.session.add(routine)
    db.session.commit()

    response = test_client.get(url_for('edit_routine', routine_id=routine.id))
    assert response.status_code == 200
    assert b'Edit Routine' in response.data


def test_edit_routine_post(test_client):
    routine = Routine.query.first()
    response = test_client.post(url_for('edit_routine', routine_id=routine.id), data={
        'name': 'Evening Exercise',
        'time': '18:00',
        'frequency': 'Daily',
        'category': 'Health'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Routine updated successfully!' in response.data
    assert b'Evening Exercise' in response.data


def test_delete_routine(test_client):
    routine = Routine.query.first()
    response = test_client.get(url_for('delete_routine', routine_id=routine.id), follow_redirects=True)

    assert response.status_code == 200
    assert b'Routine deleted successfully!' in response.data