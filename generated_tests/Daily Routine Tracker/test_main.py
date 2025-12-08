
import pytest
from flask import url_for
from main import app, db, Routine

@pytest.fixture

def test_client():
    # Setup Flask test client
    app.config['TESTING'] = True
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
        with app.app_context():
            db.drop_all()


def test_index(test_client):
    # Test GET /
    response = test_client.get('/')
    assert response.status_code == 200
    assert b'Daily Routine Tracker' in response.data


def test_add_routine_get(test_client):
    # Test GET /add
    response = test_client.get('/add')
    assert response.status_code == 200
    assert b'Add New Routine' in response.data


def test_add_routine_post(test_client):
    # Test POST /add
    response = test_client.post('/add', data={
        'name': 'Morning Run',
        'time': '06:30',
        'frequency': 'Daily',
        'category': 'Exercise'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Routine added successfully!' in response.data
    assert b'Morning Run' in response.data


def test_add_invalid_time(test_client):
    # Test POST /add with invalid time
    response = test_client.post('/add', data={
        'name': 'Invalid Time',
        'time': '25:61',
        'frequency': 'Daily',
        'category': 'Error Test'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Invalid time format. Please use HH:MM.' in response.data


def test_edit_routine_get(test_client):
    # Setup a routine
    new_routine = Routine(name='Evening Walk', time='19:00', frequency='Daily', category='Exercise')
    db.session.add(new_routine)
    db.session.commit()

    # Test GET /edit/<int:routine_id>
    response = test_client.get(url_for('edit_routine', routine_id=new_routine.id))
    assert response.status_code == 200
    assert b'Edit Routine' in response.data


def test_edit_routine_post(test_client):
    # Setup a routine
    new_routine = Routine(name='Evening Walk', time='19:00', frequency='Daily', category='Exercise')
    db.session.add(new_routine)
    db.session.commit()

    # Test POST /edit/<int:routine_id>
    response = test_client.post(url_for('edit_routine', routine_id=new_routine.id), data={
        'name': 'Evening Stroll',
        'time': '19:30',
        'frequency': 'Daily',
        'category': 'Exercise'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Routine updated successfully!' in response.data
    assert b'Evening Stroll' in response.data


def test_delete_routine(test_client):
    # Setup a routine
    new_routine = Routine(name='Evening Walk', time='19:00', frequency='Daily', category='Exercise')
    db.session.add(new_routine)
    db.session.commit()

    # Test DELETE /delete/<int:routine_id>
    response = test_client.get(url_for('delete_routine', routine_id=new_routine.id), follow_redirects=True)
    assert response.status_code == 200
    assert b'Routine deleted successfully!' in response.data
    assert b'Evening Walk' not in response.data
