from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date, timedelta
from ai import estimate_nutrition

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///calories.db'
db = SQLAlchemy(app)

class FoodEntry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    food = db.Column(db.String(200), nullable=False)
    date = db.Column(db.DateTime, default=datetime.now)
    # Нові колонки: можуть бути порожніми, якщо AI не відповів
    calories = db.Column(db.Integer)
    protein = db.Column(db.Float)
    carbs = db.Column(db.Float)
    fat = db.Column(db.Float)
    fiber = db.Column(db.Float)

def to_number(value, cast=float):
    """Рядок з форми -> число, або None якщо порожньо чи некоректно."""
    try:
        return cast(value) if value else None
    except ValueError:
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calories')
def calories():
    # Дата з адреси (/calories?date=2026-11-29), інакше сьогодні
    date_str = request.args.get('date')
    try:
        selected = date.fromisoformat(date_str) if date_str else date.today()
    except ValueError:
        selected = date.today()  # некоректна дата в адресі

    day_start = datetime.combine(selected, datetime.min.time())
    day_end = day_start + timedelta(days=1)
    entries = (FoodEntry.query
               .filter(FoodEntry.date >= day_start, FoodEntry.date < day_end)
               .order_by(FoodEntry.date.desc())
               .all())

    totals = {
        'calories': sum(e.calories or 0 for e in entries),
        'protein': sum(e.protein or 0 for e in entries),
        'carbs': sum(e.carbs or 0 for e in entries),
        'fat': sum(e.fat or 0 for e in entries),
        'fiber': sum(e.fiber or 0 for e in entries),
    }
    return render_template(
        'calories.html',
        entries=entries,
        totals=totals,
        selected=selected,
        prev_day=selected - timedelta(days=1),
        next_day=selected + timedelta(days=1),
        is_today=(selected == date.today()),
    )

@app.route('/add', methods=['POST'])
def add():
    food = request.form.get('food')
    if not food:
        return redirect(url_for('calories'))

    manual = {
        'calories': to_number(request.form.get('calories'), int),
        'protein': to_number(request.form.get('protein')),
        'carbs': to_number(request.form.get('carbs')),
        'fat': to_number(request.form.get('fat')),
        'fiber': to_number(request.form.get('fiber')),
    }

    if any(v is not None for v in manual.values()):
        # Користувач ввів цифри сам: AI не питаємо, порожні поля = 0
        nutrition = {k: (v or 0) for k, v in manual.items()}
    else:
        nutrition = estimate_nutrition(food) or {}

    entry = FoodEntry(
        food=food,
        calories=nutrition.get('calories'),
        protein=nutrition.get('protein'),
        carbs=nutrition.get('carbs'),
        fat=nutrition.get('fat'),
        fiber=nutrition.get('fiber'),
    )
    db.session.add(entry)
    db.session.commit()
    return redirect(url_for('calories'))

@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete(entry_id):
    entry = db.get_or_404(FoodEntry, entry_id)
    db.session.delete(entry)
    db.session.commit()
    return redirect(request.referrer or url_for('calories'))

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)