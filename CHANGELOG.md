# Changelog

## [0.4.0] - 2026-12-16
### Added
- User profile: weight, height, age, sex, activity level and goal
- Daily calorie and nutrient targets (Mifflin-St Jeor formula)
- Progress bars toward daily targets on the calories page

## [0.3.0] - 2026-12-08
### Added
- Delete button for food entries
- Day-by-day history with previous/next navigation
- Manual nutrition entry (e.g. from a food label), skips the AI call
- Fiber tracking

### Fixed
- requirements.txt now lists the actual dependencies

## [0.2.0] - 2026-11-27
### Added
- AI nutrition estimation from text using Gemini API (gemini-3.5-flash-lite)
- Calories, protein, carbs and fat stored for each entry
- Daily totals on the calories page

## [0.1.0] - 2026-11-27
### Added
- Flask app structure with base template and navigation
- Home page with feature cards
- Calories page: add food entries and view history
- SQLite database with FoodEntry model