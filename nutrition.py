"""Розрахунок денної норми калорій і нутрієнтів."""

# Коефіцієнти активності для формули TDEE
ACTIVITY_FACTORS = {
    "sedentary": 1.2,  # сидячий спосіб життя
    "light": 1.375,  # легкі тренування 1-3 рази на тиждень
    "moderate": 1.55,  # тренування 3-5 разів на тиждень
    "active": 1.725,  # тренування 6-7 разів на тиждень
    "very_active": 1.9,  # фізична робота + тренування
}

# Скільки калорій додати чи відняти залежно від цілі
GOAL_ADJUSTMENT = {"lose": -500, "maintain": 0, "gain": 300}


def calculate_targets(weight, height, age, sex, activity, goal):
    """Повертає словник з денною нормою калорій і нутрієнтів."""
    # Базовий обмін (BMR) за формулою Mifflin-St Jeor
    bmr = 10 * weight + 6.25 * height - 5 * age + (5 if sex == "male" else -161)

    # Загальні витрати з урахуванням активності (TDEE) і ціль
    calories = round(bmr * ACTIVITY_FACTORS[activity] + GOAL_ADJUSTMENT[goal])

    protein = round(weight * 1.8)  # 1.8 г на кг ваги
    fat = round(calories * 0.25 / 9)  # 25% калорій, 9 ккал у грамі
    # решта калорій, 4 ккал у грамі
    carbs = round((calories - protein * 4 - fat * 9) / 4)
    fiber = round(calories / 1000 * 14)  # 14 г на кожні 1000 ккал

    return {
        "calories": calories,
        "protein": protein,
        "carbs": carbs,
        "fat": fat,
        "fiber": fiber,
    }
