import pytest
from unittest.mock import MagicMock
from datetime import time
from src.utils import get_openai_recommendations
from src.models import Routine

@pytest.fixture
def mock_openai():
    mock_client = MagicMock()
    mock_openai_response = MagicMock()
    mock_openai_response.choices[0].message.content = 'Sample recommendation text.'
    mock_client.chat.completions.create.return_value = mock_openai_response
    return mock_client


def test_get_openai_recommendations_with_api_key(monkeypatch, mock_openai):
    monkeypatch.setattr('src.utils.client', mock_openai)
    routines = [Routine(name='Morning Jog', time=time(6, 0), frequency='Daily', category='Health')]
    recommendations = get_openai_recommendations(routines)
    assert recommendations == 'Sample recommendation text.'


def test_get_openai_recommendations_without_api_key(monkeypatch):
    monkeypatch.setattr('src.utils.client', None)
    routines = [Routine(name='Morning Jog', time=time(6, 0), frequency='Daily', category='Health')]
    recommendations = get_openai_recommendations(routines)
    assert recommendations == 'OpenAI API key not found. Recommendations unavailable.'


def test_get_openai_recommendations_api_error(monkeypatch, mock_openai):
    monkeypatch.setattr('src.utils.client', mock_openai)
    mock_openai.chat.completions.create.side_effect = Exception('API call failed')
    routines = [Routine(name='Morning Jog', time=time(6, 0), frequency='Daily', category='Health')]
    recommendations = get_openai_recommendations(routines)
    assert recommendations == 'Error generating recommendations: API call failed'