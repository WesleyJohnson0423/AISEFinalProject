"""
Test file for the Daily Routine Tracker Flask application
Tests the actual generated code structure
"""
import pytest
import sys
import os
from datetime import time

# Add the generated code directory to path
code_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'generated_code', 'Daily Routine Tracker')
sys.path.insert(0, code_dir)

from main import app
from src.models import Routine, db, init_db


@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SERVER_NAME'] = 'localhost'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    with app.app_context():
        init_db(db)
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_index_route(client):
    """Test the home page route"""
    response = client.get('/')
    assert response.status_code == 200


def test_add_route_get(client):
    """Test the add routine page (GET)"""
    response = client.get('/add')
    assert response.status_code == 200


def test_add_route_post(client):
    """Test adding a new routine (POST)"""
    response = client.post('/add', data={
        'name': 'Morning Exercise',
        'time': '08:00',
        'frequency': 'Daily',
        'category': 'Health'
    }, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify routine was added
    with app.app_context():
        routine = Routine.query.filter_by(name='Morning Exercise').first()
        assert routine is not None
        assert routine.time == time(8, 0)
        assert routine.frequency == 'Daily'
        assert routine.category == 'Health'


def test_add_route_invalid_time(client):
    """Test adding routine with invalid time format"""
    response = client.post('/add', data={
        'name': 'Test Routine',
        'time': 'invalid',
        'frequency': 'Daily',
        'category': 'Test'
    })
    # Should handle error gracefully
    assert response.status_code in [200, 400]


def test_edit_route_get(client):
    """Test the edit routine page (GET)"""
    # First create a routine
    with app.app_context():
        routine = Routine(
            name='Test Routine',
            time=time(9, 0),
            frequency='Daily',
            category='Test'
        )
        db.session.add(routine)
        db.session.commit()
        routine_id = routine.id
    
    response = client.get(f'/edit/{routine_id}')
    assert response.status_code == 200


def test_edit_route_post(client):
    """Test editing a routine (POST)"""
    # First create a routine
    with app.app_context():
        routine = Routine(
            name='Original Name',
            time=time(9, 0),
            frequency='Daily',
            category='Test'
        )
        db.session.add(routine)
        db.session.commit()
        routine_id = routine.id
    
    # Edit the routine
    response = client.post(f'/edit/{routine_id}', data={
        'name': 'Updated Name',
        'time': '10:00',
        'frequency': 'Weekly',
        'category': 'Updated'
    }, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify routine was updated
    with app.app_context():
        routine = Routine.query.get(routine_id)
        assert routine.name == 'Updated Name'
        assert routine.time == time(10, 0)
        assert routine.frequency == 'Weekly'


def test_delete_route(client):
    """Test deleting a routine"""
    # First create a routine
    with app.app_context():
        routine = Routine(
            name='To Delete',
            time=time(11, 0),
            frequency='Daily',
            category='Test'
        )
        db.session.add(routine)
        db.session.commit()
        routine_id = routine.id
    
    # Delete the routine
    response = client.post(f'/delete/{routine_id}', follow_redirects=True)
    assert response.status_code == 200
    
    # Verify routine was deleted
    with app.app_context():
        routine = Routine.query.get(routine_id)
        assert routine is None


def test_routine_model(client):
    """Test the Routine model"""
    with app.app_context():
        routine = Routine(
            name='Test Routine',
            time=time(12, 30),
            frequency='Daily',
            category='Health'
        )
        db.session.add(routine)
        db.session.commit()
        
        assert routine.id is not None
        assert routine.name == 'Test Routine'
        assert routine.time == time(12, 30)
        assert routine.frequency == 'Daily'
        assert routine.category == 'Health'
