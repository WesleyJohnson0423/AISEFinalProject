# Daily Routine Tracker

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DailyRoutineTracker
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up OpenAI API Key**
   - Ensure the `.env` file in the parent directory contains `OPENAI_API_KEY=<your-api-key>`

5. **Run the application**
   ```bash
   python main.py
   ```

6. **Access the application**
   - Open your web browser and go to `http://127.0.0.1:5000`

## Features
- Add, edit, and delete daily routines
- Receive personalized recommendations for routine optimization
- Track routine completion and consistency
- Set reminders for routines

## Requirements
- Python 3.7+
- OpenAI API Key

## Dependencies
- Flask
- Flask-SQLAlchemy
- OpenAI
- Python-dotenv

## License
This project is licensed under the MIT License.
