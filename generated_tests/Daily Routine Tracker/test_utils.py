
import pytest
from src.utils import get_openai_recommendations
from unittest.mock import patch
from src.models import Routine

@patch('src.utils.client.chat.completions.create')
def test_get_openai_recommendations(mock_create):
    # Mock the OpenAI API response
    mock_create.return_value.choices = [
        {'message': {'content': 'Recommendation: Improve your morning routine.'}}
    ]

    routines = [Routine(name='Morning Run', time='06:30', frequency='Daily', category='Exercise')]
    recommendations = get_openai_recommendations(routines)
    assert 'Recommendation: Improve your morning routine.' in recommendations


def test_get_openai_recommendations_error():
    with patch('src.utils.client.chat.completions.create', side_effect=Exception('API Error')):
        routines = [Routine(name='Morning Run', time='06:30', frequency='Daily', category='Exercise')]
        recommendations = get_openai_recommendations(routines)
        assert 'Error generating recommendations: API Error' in recommendations
