from datetime import date, datetime, timedelta

from flask import Flask, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

from ai import estimate_nutrition
from nutrition import ACTIVITY_FACTORS, GOAL_ADJUSTMENT, calculate_targets

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///calories.db"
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


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    weight = db.Column(db.Float, nullable=False)  # кг
    height = db.Column(db.Float, nullable=False)  # см
    age = db.Column(db.Integer, nullable=False)
    sex = db.Column(db.String(10), nullable=False)
    activity = db.Column(db.String(20), nullable=False)
    goal = db.Column(db.String(10), nullable=False)


def to_number(value, cast=float):
    """Рядок з форми -> число, або None якщо порожньо чи некоректно."""
    try:
        return cast(value) if value else None
    except ValueError:
        return None


def get_targets():
    """Денна норма з профілю, або None, якщо профілю ще немає."""
    user = db.session.get(Profile, 1)
    if user is None:
        return None
    return calculate_targets(
        user.weight, user.height, user.age, user.sex, user.activity, user.goal
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/calories")
def calories():
    # Дата з адреси (/calories?date=2026-11-29), інакше сьогодні
    date_str = request.args.get("date")
    try:
        selected = date.fromisoformat(date_str) if date_str else date.today()
    except ValueError:
        selected = date.today()  # некоректна дата в адресі

    day_start = datetime.combine(selected, datetime.min.time())
    day_end = day_start + timedelta(days=1)
    entries = (
        FoodEntry.query.filter(FoodEntry.date >= day_start, FoodEntry.date < day_end)
        .order_by(FoodEntry.date.desc())
        .all()
    )

    totals = {
        "calories": sum(e.calories or 0 for e in entries),
        "protein": sum(e.protein or 0 for e in entries),
        "carbs": sum(e.carbs or 0 for e in entries),
        "fat": sum(e.fat or 0 for e in entries),
        "fiber": sum(e.fiber or 0 for e in entries),
    }
    return render_template(
        "calories.html",
        entries=entries,
        totals=totals,
        targets=get_targets(),
        selected=selected,
        prev_day=selected - timedelta(days=1),
        next_day=selected + timedelta(days=1),
        is_today=(selected == date.today()),
    )


@app.route("/add", methods=["POST"])
def add():
    food = request.form.get("food")
    if not food:
        return redirect(url_for("calories"))

    manual = {
        "calories": to_number(request.form.get("calories"), int),
        "protein": to_number(request.form.get("protein")),
        "carbs": to_number(request.form.get("carbs")),
        "fat": to_number(request.form.get("fat")),
        "fiber": to_number(request.form.get("fiber")),
    }

    if any(v is not None for v in manual.values()):
        # Користувач ввів цифри сам: AI не питаємо, порожні поля = 0
        nutrition = {k: (v or 0) for k, v in manual.items()}
    else:
        nutrition = estimate_nutrition(food) or {}

    entry = FoodEntry(
        food=food,
        calories=nutrition.get("calories"),
        protein=nutrition.get("protein"),
        carbs=nutrition.get("carbs"),
        fat=nutrition.get("fat"),
        fiber=nutrition.get("fiber"),
    )
    db.session.add(entry)
    db.session.commit()
    return redirect(url_for("calories"))


@app.route("/delete/<int:entry_id>", methods=["POST"])
def delete(entry_id):
    entry = db.get_or_404(FoodEntry, entry_id)
    db.session.delete(entry)
    db.session.commit()
    return redirect(request.referrer or url_for("calories"))


@app.route("/profile", methods=["GET", "POST"])
def profile():
    user = db.session.get(Profile, 1)  # поки що один профіль
    error = None

    if request.method == "POST":
        weight = to_number(request.form.get("weight"))
        height = to_number(request.form.get("height"))
        age = to_number(request.form.get("age"), int)
        sex = request.form.get("sex")
        activity = request.form.get("activity")
        goal = request.form.get("goal")

        # Перевірка даних (guard clause)
        if (
            not weight
            or not height
            or not age
            or sex not in ("male", "female")
            or activity not in ACTIVITY_FACTORS
            or goal not in GOAL_ADJUSTMENT
        ):
            error = "Please fill in all fields with valid values."
        else:
            if user is None:
                user = Profile(id=1)
                db.session.add(user)
            user.weight, user.height, user.age = weight, height, age
            user.sex, user.activity, user.goal = sex, activity, goal
            db.session.commit()
            return redirect(url_for("profile"))

    targets = get_targets()
    return render_template("profile.html", profile=user, targets=targets, error=error)


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
