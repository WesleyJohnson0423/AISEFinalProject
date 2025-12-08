import sys, os
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import time as time_class
from src.models import Routine, init_db, db
from src.utils import get_openai_recommendations

# Set up project root and paths
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Calculate paths
base_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(base_dir, 'data')
template_dir = os.path.join(base_dir, 'ui', 'templates')

# Create Flask app
app = Flask(__name__, template_folder=template_dir)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(data_dir, "routine.db")}'
app.secret_key = os.urandom(24).hex()

# Initialize database
with app.app_context():
    db.init_app(app)
    init_db(db)

@app.route('/')
def index():
    routines = Routine.query.all()
    recommendations = get_openai_recommendations(routines)
    return render_template('index.html', routines=routines, recommendations=recommendations)

@app.route('/add', methods=['GET', 'POST'])
def add_routine():
    if request.method == 'POST':
        try:
            name = request.form['name']
            time_str = request.form['time']
            hour, minute = map(int, time_str.split(':'))
            routine_time = time_class(hour, minute)
            frequency = request.form['frequency']
            category = request.form['category']
            new_routine = Routine(name=name, time=routine_time, frequency=frequency, category=category)
            db.session.add(new_routine)
            db.session.commit()
            flash('Routine added successfully!')
            get_openai_recommendations(Routine.query.all())
            return redirect(url_for('index'))
        except ValueError:
            flash('Invalid time format. Please use HH:MM.')
    return render_template('add.html')

@app.route('/edit/<int:routine_id>', methods=['GET', 'POST'])
def edit_routine(routine_id):
    routine = Routine.query.get_or_404(routine_id)
    if request.method == 'POST':
        try:
            routine.name = request.form['name']
            time_str = request.form['time']
            hour, minute = map(int, time_str.split(':'))
            routine.time = time_class(hour, minute)
            routine.frequency = request.form['frequency']
            routine.category = request.form['category']
            db.session.commit()
            flash('Routine updated successfully!')
            get_openai_recommendations(Routine.query.all())
            return redirect(url_for('index'))
        except ValueError:
            flash('Invalid time format. Please use HH:MM.')
    return render_template('edit.html', routine=routine)

@app.route('/delete/<int:routine_id>')
def delete_routine(routine_id):
    routine = Routine.query.get_or_404(routine_id)
    db.session.delete(routine)
    db.session.commit()
    flash('Routine deleted successfully!')
    get_openai_recommendations(Routine.query.all())
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
