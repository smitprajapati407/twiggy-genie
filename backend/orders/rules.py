class RuleViolation(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


DIET_ALLOWS = {
    "veg": {"veg"},
    "jain": {"veg"},
    "eggetarian": {"veg", "egg"},
    "nonveg": {"veg", "egg", "nonveg"},
}


def check_dish_for_user(user, dish):
    if not dish.restaurant.is_open:
        raise RuleViolation(
            "restaurant_closed", f"{dish.restaurant.name} is closed and can't take orders."
        )

    hits = set(dish.allergens) & set(user.allergens)
    if hits:
        raise RuleViolation(
            "allergen", f"{dish.name} contains {sorted(hits)}, which is in your allergens."
        )

    if dish.veg_type not in DIET_ALLOWS[user.diet]:
        raise RuleViolation(
            "diet", f"{dish.name} is {dish.veg_type}, which doesn't match your {user.diet} diet."
        )

    if user.diet == "jain" and not dish.jain_friendly:
        raise RuleViolation("diet", f"{dish.name} is not Jain-friendly.")