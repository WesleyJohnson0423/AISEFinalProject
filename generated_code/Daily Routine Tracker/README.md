# Daily Routine Tracker

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd <repository-directory>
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
   - Ensure you have an OpenAI API key.
   - Create a `.env` file in the project root (if not using the parent system's .env) and add:
     ```
     OPENAI_API_KEY=your_openai_api_key_here
     ```

5. **Run the application**
   ```bash
   python main.py
   ```

6. **Access the application**
   - Open your web browser and go to `http://127.0.0.1:5000`

## Features
- Create, edit, and delete routines
- View personalized recommendations
- Track routine completion
- Set reminders

## File Structure
- `main.py`: Main application entry point
- `src/`: Contains models and utility functions
- `ui/templates/`: HTML templates for the UI
- `data/`: Directory for database storage
