from drafter import *
from dataclasses import dataclass

set_website_title("My Meal Planner")
set_site_information(
    author="Jailen Drayton",
    description="Find a meal plan that fits your diet, budget, and goals.",
    sources="Thanks to the Drafter docs",
    planning=["plan.pdf", "design.pdf"],
    links=["https://github.com/Jai-dra08/your-repository"]
)
hide_debug_information()
set_website_framed(False)

# ------------------------------------------------------------- theme
# add_website_css(selector, css) styles the whole site. If your Drafter
# version names this differently, check the Drafter docs on styling.
add_website_css("body", "background-color: #fff4e0; color: #3b2a20; "
                        "font-family: Georgia, serif; font-size: 18px;")
add_website_css("h1", "color: #b5441b; border-bottom: 3px solid #e8a33d; "
                      "padding-bottom: 6px;")
add_website_css("button", "background-color: #b5441b; color: white; "
                          "border: none; border-radius: 8px; "
                          "padding: 8px 16px; margin: 6px 6px 6px 0; "
                          "font-size: 16px; cursor: pointer;")
add_website_css("input[type=text]", "border: 2px solid #e8a33d; "
                                    "border-radius: 6px; padding: 6px;")
add_website_css("select", "border: 2px solid #e8a33d; border-radius: 6px; "
                          "padding: 6px;")


# -------------------------------------------------------------- data
@dataclass
class Food:
    name: str
    classification: str
    price: float


@dataclass
class State:
    meal_types: list[str]
    favored_foods: list[Food]
    budget: float
    chosen_diets: list[str]
    personal_goal: str
    plan: list[Food]
    # Remembered form entries, so going back doesn't wipe them out
    favorites_text: str
    budget_text: str


MEAL_TYPES = ["Breakfast", "Lunch", "Dinner"]
# No "No diet" box: leaving every diet unchecked means no restrictions.
DIETS = ["Vegetarian", "Vegan", "Keto", "Mediterranean",
         "Pescatarian", "Flexitarian", "Carnivore"]

# NOTE: classifications and prices are made up.
MENU = {
    "Breakfast": [
        Food("Oatmeal", "Grain", 2.50),
        Food("Scrambled eggs", "Egg", 3.00),
        Food("Pancakes", "Grain", 4.00),
        Food("Bacon", "Meat", 3.50),
        Food("Banana bread", "Fruit", 2.75),
        Food("Yogurt parfait", "Dairy", 3.25),
        Food("Doughnuts", "Grain", 2.00),
    ],
    "Lunch": [
        Food("Tuna salad", "Seafood", 6.50),
        Food("Grilled cheese", "Dairy", 4.50),
        Food("Quinoa bowl", "Grain", 6.00),
        Food("Tomato soup", "Vegetable", 3.50),
        Food("Buffalo chicken wrap", "Meat", 7.00),
        Food("Pasta salad", "Grain", 5.00),
    ],
    "Dinner": [
        Food("Seared salmon", "Seafood", 12.00),
        Food("Chicken parmesan", "Meat", 11.00),
        Food("Vegetable stir fry", "Vegetable", 8.00),
        Food("Beef stew", "Meat", 10.00),
        Food("Macaroni and cheese", "Dairy", 6.00),
        Food("Fruit and rice bowl", "Fruit", 5.50),
        Food("Crab cakes", "Seafood", 13.00),
    ],
}

ALL_CLASSES = ["Meat", "Seafood", "Dairy", "Egg", "Vegetable", "Fruit", "Grain"]

DIET_CLASSES = {
    "Vegetarian": ["Dairy", "Egg", "Vegetable", "Fruit", "Grain"],
    "Vegan": ["Vegetable", "Fruit", "Grain"],
    "Keto": ["Meat", "Seafood", "Dairy", "Egg", "Vegetable"],
    "Mediterranean": ALL_CLASSES,
    "Pescatarian": ["Seafood", "Dairy", "Egg", "Vegetable", "Fruit", "Grain"],
    "Flexitarian": ALL_CLASSES,
    "Carnivore": ["Meat", "Seafood", "Egg", "Dairy"],
}

DIET_BANNED_NAMES = {
    "Mediterranean": ["Bacon", "Doughnuts"],
    "Keto": ["Banana bread"],
}


# ----------------------------------------------------------- helpers
def diet_ok(food: Food, diet: str) -> bool:
    """Does this food fit one diet?"""
    if food.classification not in DIET_CLASSES[diet]:
        return False
    if diet in DIET_BANNED_NAMES and food.name in DIET_BANNED_NAMES[diet]:
        return False
    return True


def diets_ok(food: Food, diets: list[str]) -> bool:
    """Does this food fit EVERY chosen diet? No diets chosen means yes."""
    for diet in diets:
        if not diet_ok(food, diet):
            return False
    return True


def parse_budget(text: str) -> float:
    """Turn the budget text into a number, or -1.0 if it isn't valid."""
    cleaned = text.strip()
    try:
        value = float(cleaned)
    except ValueError:
        return -1.0
    if value < 0:
        return -1.0
    return value


def picked(names: list[str], flags: list[bool]) -> list[str]:
    """The names whose matching checkbox was checked."""
    result = []
    for index in range(len(names)):
        if flags[index]:
            result.append(names[index])
    return result


def foods_for_meals(meal_types: list[str]) -> list[Food]:
    result = []
    for meal in meal_types:
        for food in MENU[meal]:
            result.append(food)
    return result


def all_foods_list() -> list[Food]:
    return foods_for_meals(MEAL_TYPES)


def find_favorites(meal_types: list[str], favorites_text: str) -> list[Food]:
    words = []
    for piece in favorites_text.split(","):
        cleaned = piece.strip().lower()
        if cleaned:
            words.append(cleaned)
    result = []
    for food in foods_for_meals(meal_types):
        for word in words:
            if word in food.name.lower():
                result.append(food)
                break
    return result


def fits(state: State, food: Food) -> bool:
    return food.price <= state.budget and diets_ok(food, state.chosen_diets)


def matching_foods(state: State) -> list[Food]:
    result = []
    for food in foods_for_meals(state.meal_types):
        if fits(state, food):
            result.append(food)
    return result


def names_of(foods: list[Food]) -> list[str]:
    result = []
    for food in foods:
        result.append(food.name)
    return result


def total_cost(foods: list[Food]) -> float:
    total = 0.0
    for food in foods:
        total += food.price
    return total


def is_favored(state: State, food: Food) -> bool:
    for favorite in state.favored_foods:
        if favorite.name == food.name:
            return True
    return False


def money(amount: float) -> str:
    return "$" + format(amount, ".2f")


def listing(items: list[str], empty_text: str) -> str:
    if len(items) == 0:
        return empty_text
    return ", ".join(items)


# ------------------------------------------------------------ routes
@route
def index(state: State) -> Page:
    return Page(state, [
        Header("Meal Planner"),
        "Tell us your diet, budget, and goals, and we'll help you build a meal plan.\n",
        Button("Create Plan", give_preferences),
    ])


@route
def give_preferences(state: State) -> Page:
    # Every input starts with whatever the user entered last time.
    content = [Header("Your Preferences"), "Meal type(s):\n"]
    for meal in MEAL_TYPES:
        content.append(CheckBox(meal.lower(), meal in state.meal_types))
        content.append(meal + "\n")
    content.append("\nDiet(s) (leave all unchecked for no restrictions):\n")
    for diet in DIETS:
        content.append(CheckBox(diet.lower(), diet in state.chosen_diets))
        content.append(diet + "\n")
    content.append("\nPrioritized foods (separate with commas): ")
    content.append(TextBox("favorites", state.favorites_text))
    content.append("\nWhy are you meal planning? ")
    content.append(TextBox("goal", state.personal_goal))
    content.append("\nHighest price per food (in dollars): ")
    content.append(TextBox("budget", state.budget_text))
    content.append("\n")
    content.append(Button("Submit", diet_results))
    content.append(Button("Back", index))
    return Page(state, content)


@route
def diet_results(state: State, breakfast: bool, lunch: bool, dinner: bool,
                 vegetarian: bool, vegan: bool, keto: bool,
                 mediterranean: bool, pescatarian: bool, flexitarian: bool,
                 carnivore: bool, favorites: str, goal: str,
                 budget: str) -> Page:
    # Save everything first, so nothing is lost if validation fails.
    state.meal_types = picked(MEAL_TYPES, [breakfast, lunch, dinner])
    state.chosen_diets = picked(DIETS, [vegetarian, vegan, keto, mediterranean,
                                        pescatarian, flexitarian, carnivore])
    state.favorites_text = favorites
    state.personal_goal = goal
    state.budget_text = budget

    if len(state.meal_types) == 0:
        return Page(state, [
            Header("Pick a Meal Type"),
            "Please check at least one meal type.\n",
            Button("Back", give_preferences),
        ])
    amount = parse_budget(budget)
    if amount < 0:
        return Page(state, [
            Header("Invalid Budget"),
            "Please enter the budget as a number, like 8 or 12.50.\n",
            Button("Back", give_preferences),
        ])
    state.budget = amount
    state.favored_foods = find_favorites(state.meal_types, favorites)

    # Drop plan items that no longer fit the new preferences.
    kept = []
    for food in state.plan:
        if fits(state, food):
            kept.append(food)
    state.plan = kept
    return show_results(state)


@route
def show_results(state: State) -> Page:
    matches = matching_foods(state)
    return Page(state, [
        Header("Your Results"),
        "Meal type(s): " + listing(state.meal_types, "none") + "\n",
        "Diet(s): " + listing(state.chosen_diets, "no restrictions") + "\n",
        "Budget per food: " + money(state.budget) + "\n",
        "Why you're meal planning: " + state.personal_goal + "\n",
        "Prioritized foods found: "
        + listing(names_of(state.favored_foods), "none") + "\n",
        str(len(matches)) + " foods fit your diet and budget.\n",
        Button("See Recommended Foods", search_results),
        Button("Change Preferences", give_preferences),
    ])


@route
def search_results(state: State) -> Page:
    matches = matching_foods(state)
    content = [Header("Recommended Foods")]
    if len(matches) == 0:
        content.append("No foods fit your diet and budget. Try changing your preferences, or browse everything.\n")
    else:
        for food in matches:
            line = food.name + " (" + food.classification + ") " + money(food.price)
            if is_favored(state, food):
                line = "* " + line + "  <- one of your prioritized foods"
            content.append(line + "\n")
        content.append("\nPick a food to add: ")
        content.append(SelectBox("food_name", names_of(matches), matches[0].name))
        content.append(Button("Add to Plan", add_to_plan))
    content.append(Button("See All Foods", all_foods))
    content.append(Button("View My Plan", show_plan))
    content.append(Button("Back", show_results))
    return Page(state, content)


@route
def all_foods(state: State) -> Page:
    content = [Header("All Foods"),
               "Foods marked [fits] match your diet and budget.\n"]
    everything = all_foods_list()
    for meal in MEAL_TYPES:
        content.append("\n" + meal + "\n")
        for food in MENU[meal]:
            tag = "[fits]" if fits(state, food) else "[outside your filters]"
            content.append(food.name + " (" + food.classification + ") "
                           + money(food.price) + " " + tag + "\n")
    content.append("\nPick a food to add: ")
    content.append(SelectBox("food_name", names_of(everything), everything[0].name))
    content.append(Button("Add to Plan", add_to_plan))
    content.append(Button("View My Plan", show_plan))
    content.append(Button("Back to Recommended", search_results))
    return Page(state, content)


@route
def add_to_plan(state: State, food_name: str) -> Page:
    if food_name not in names_of(state.plan):
        for food in all_foods_list():
            if food.name == food_name:
                state.plan.append(food)
    return show_plan(state)


@route
def remove_from_plan(state: State, food_name: str) -> Page:
    kept = []
    for food in state.plan:
        if food.name != food_name:
            kept.append(food)
    state.plan = kept
    return show_plan(state)


@route
def show_plan(state: State) -> Page:
    content = [Header("Your Current Plan")]
    if len(state.plan) == 0:
        content.append("Your plan is empty. Add some foods first.\n")
        content.append(Button("Recommended Foods", search_results))
        content.append(Button("All Foods", all_foods))
        return Page(state, content)
    for food in state.plan:
        content.append(food.name + " - " + money(food.price) + "\n")
    content.append("Total: " + money(total_cost(state.plan)) + "\n")
    content.append("\nPick a food to remove: ")
    content.append(SelectBox("food_name", names_of(state.plan), state.plan[0].name))
    content.append(Button("Remove", remove_from_plan))
    content.append(Button("Recommended Foods", search_results))
    content.append(Button("All Foods", all_foods))
    content.append(Button("Finish Plan", complete_plan))
    return Page(state, content)


@route
def complete_plan(state: State) -> Page:
    content = [Header("Your Finished Meal Plan")]
    content.append("Why you're meal planning: " + state.personal_goal + "\n")
    content.append("Diet(s): " + listing(state.chosen_diets, "no restrictions") + "\n\n")
    for food in state.plan:
        content.append("- " + food.name + " (" + money(food.price) + ")\n")
    content.append("\nTotal cost: " + money(total_cost(state.plan)) + "\n")
    content.append(Button("Edit Plan", show_plan))
    content.append(Button("Start A New Plan", start_over))
    return Page(state, content)


@route
def start_over(state: State) -> Page:
    state.meal_types = []
    state.favored_foods = []
    state.budget = 0.0
    state.chosen_diets = []
    state.personal_goal = ""
    state.plan = []
    state.favorites_text = ""
    state.budget_text = ""
    return index(state)


# ------------------------------------------------------------- tests
assert_equal(diet_ok(Food("Bacon", "Meat", 3.5), "Vegan"), False)
assert_equal(diet_ok(Food("Oatmeal", "Grain", 2.5), "Vegan"), True)
assert_equal(diets_ok(Food("Bacon", "Meat", 3.5), []), True)
assert_equal(diets_ok(Food("Bacon", "Meat", 3.5), ["Keto", "Vegan"]), False)
assert_equal(diets_ok(Food("Tuna salad", "Seafood", 6.5), ["Keto", "Pescatarian"]), True)
assert_equal(picked(["A", "B", "C"], [True, False, True]), ["A", "C"])
assert_equal(parse_budget("12.50"), 12.5)
assert_equal(parse_budget("abc"), -1.0)
assert_equal(total_cost([Food("A", "Grain", 1.5), Food("B", "Meat", 2.0)]), 3.5)

start_server(State([], [], 0.0, [], "", [], "", ""))
