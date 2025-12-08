import pytest
from unittest.mock import patch, Mock
from src.utils import get_openai_recommendations
from src.models import Routine

class TestUtils:
    @patch('src.utils.client')
    def test_get_openai_recommendations_success(self, mock_client):
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='Recommendation text'))]
        mock_client.chat.completions.create.return_value = mock_response

        routines = [Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')]
        result = get_openai_recommendations(routines)
        assert result == 'Recommendation text'

    @patch('src.utils.client')
    def test_get_openai_recommendations_no_api_key(self, mock_client):
        with patch('src.utils.api_key', None):
            routines = [Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')]
            result = get_openai_recommendations(routines)
            assert result == 'OpenAI API key not found. Please check your environment settings.'

    @patch('src.utils.client')
    def test_get_openai_recommendations_error(self, mock_client):
        mock_client.chat.completions.create.side_effect = Exception('API error')
        routines = [Routine(name='Morning Run', time='07:00', frequency='Daily', category='Exercise')]
        result = get_openai_recommendations(routines)
        assert result.startswith('Error generating recommendations: API error')
