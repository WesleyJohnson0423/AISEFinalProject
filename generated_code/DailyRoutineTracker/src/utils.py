from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables
current_file = os.path.abspath(__file__)
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_file)))
parent_env = os.path.join(project_root, '.env')
load_dotenv(parent_env)
load_dotenv()  # Fallback

api_key = os.getenv('OPENAI_API_KEY')

if api_key:
    client = OpenAI(api_key=api_key)
else:
    client = None


def get_openai_recommendations(routines):
    if not client:
        return 'OpenAI API key not found. Recommendations unavailable.'

    prompt = """
    Analyze the following daily routines and provide personalized optimization recommendations:
    """
    for routine in routines:
        prompt += f"- {routine.name} at {routine.time}, {routine.frequency}, {routine.category}\n"
    prompt += "Consider: time distribution, conflicts, balance, health patterns. Provide 3-5 recommendations with clear reasoning for each."

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=300
        )
        recommendations_text = response.choices[0].message.content
        return recommendations_text
    except Exception as e:
        return f'Error generating recommendations: {str(e)}'
