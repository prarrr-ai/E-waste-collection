

REWARD_TABLE = {
    "mobile": [(0, 1, 10), (1, 5, 40), (5, float("inf"), 80)],
    "laptop": [(0, 1, 8), (1, 5, 30), (5, float("inf"), 60)],
    "battery": [(0, 1, 6), (1, 5, 20), (5, float("inf"), 40)],
    "charger": [(0, 1, 4), (1, 5, 15), (5, float("inf"), 30)],
    "cable": [(0, 1, 3), (1, 5, 10), (5, float("inf"), 20)]
}

MONTHLY_POINTS_CAP = 500
STREAK_BONUS = 20
STREAK_DAYS = 7
DUPLICATE_WINDOW_MINUTES = 10

contributors = {}
inventory = []


def get_slab_points(category, weight):
    slabs = REWARD_TABLE.get(category)

    if not slabs:
        return None

    for minimum, maximum, points in slabs:
        if minimum <= weight < maximum:
            return points

    return None


def register_contributor():
    contributor_id = input("Enter contributor ID: ").strip()
    name = input("Enter contributor name: ").strip()

    if not contributor_id or not name:
        print("Contributor ID and name are required.")
    elif contributor_id in contributors:
        print("That contributor ID is already registered.")
    else:
        contributors[contributor_id] = {
            "name": name,
            "points": 0,
            "monthly_points": {},
            "last_contribution": None
        }
        print("Contributor registered.")


def submit_item():
    contributor_id = input("Enter contributor ID: ").strip()

    if contributor_id not in contributors:
        print("Contributor not found. Register them first.")
        return

    item_id = input("Enter item ID: ").strip()
    category = input("Enter item category: ").strip().lower()

    if not item_id:
        print("Item ID is required.")
        return

    if category not in REWARD_TABLE:
        print("Unknown category or missing reward table entry.")
        print("Available categories:", ", ".join(REWARD_TABLE))
        return

    try:
        weight = float(input("Enter item weight in kilograms: "))
    except ValueError:
        print("Weight must be a number.")
        return

    if weight <= 0:
        print("Weight must be greater than zero.")
        return

    try:
        timestamp_text = input(
            "Enter submission date and time (YYYY-MM-DD HH:MM), "
            "or press Enter for now: "
        ).strip()

        if timestamp_text:
            submitted_at = datetime.strptime(timestamp_text, "%Y-%m-%d %H:%M")
        else:
            submitted_at = datetime.now()
    except ValueError:
        print("Use the date and time format YYYY-MM-DD HH:MM.")
        return

    # Check for a recent submission with the same contributor, item ID,
    # category, and weight within the duplicate time window.
    for record in inventory:
        same_submission = (
            record["contributor_id"] == contributor_id
            and record["item_id"] == item_id
            and record["category"] == category
            and record["weight"] == weight
        )
        within_window = abs(
            (submitted_at - record["timestamp"]).total_seconds()
        ) <= DUPLICATE_WINDOW_MINUTES * 60

        if same_submission and within_window:
            print("Possible duplicate: matching submission found in the time window.")
            return

    base_points = get_slab_points(category, weight)

    if base_points is None:
        print("No reward table slab matches this item's weight.")
        return

    contributor = contributors[contributor_id]
    month_key = submitted_at.strftime("%Y-%m")
    already_awarded = contributor["monthly_points"].get(month_key, 0)
    remaining_cap = max(0, MONTHLY_POINTS_CAP - already_awarded)

    streak_bonus = 0
    last_contribution = contributor["last_contribution"]

    if last_contribution is not None:
        days_between = (submitted_at.date() - last_contribution.date()).days
        if 1 <= days_between <= STREAK_DAYS:
            streak_bonus = STREAK_BONUS

    requested_points = base_points + streak_bonus
    awarded_points = min(requested_points, remaining_cap)

    contributor["points"] += awarded_points
    contributor["monthly_points"][month_key] = already_awarded + awarded_points
    contributor["last_contribution"] = submitted_at

    inventory.append({
        "contributor_id": contributor_id,
        "item_id": item_id,
        "category": category,
        "weight": weight,
        "timestamp": submitted_at,
        "base_points": base_points,
        "streak_bonus": streak_bonus,
        "points_awarded": awarded_points
    })

    print(f"Base points: {base_points}")
    print(f"Streak bonus: {streak_bonus}")
    print(f"Points awarded: {awarded_points}")
    print(f"Monthly points: {contributor['monthly_points'][month_key]}/{MONTHLY_POINTS_CAP}")


def redeem_points():
    contributor_id = input("Enter contributor ID: ").strip()

    if contributor_id not in contributors:
        print("Contributor not found.")
        return

    try:
        points_to_redeem = int(input("Enter points to redeem: "))
    except ValueError:
        print("Enter a whole number of points.")
        return

    contributor = contributors[contributor_id]

    if points_to_redeem <= 0:
        print("Redemption points must be greater than zero.")
    elif points_to_redeem > contributor["points"]:
        print("Redemption denied: insufficient points.")
    else:
        contributor["points"] -= points_to_redeem
        print(f"Redeemed {points_to_redeem} points.")
        print(f"Remaining balance: {contributor['points']} points.")


def show_inventory():
    print("\n--- Collection Centre Inventory ---")

    if not inventory:
        print("No items have been collected.")
        return

    for record in inventory:
        print(
            f"Contributor: {record['contributor_id']} | "
            f"Item: {record['item_id']} | "
            f"Category: {record['category']} | "
            f"Weight: {record['weight']:.2f} kg | "
            f"Submitted: {record['timestamp']} | "
            f"Points: {record['points_awarded']}"
        )


def show_leaderboard():
    print("\n--- Contributor Leaderboard ---")

    ranked = sorted(
        contributors.items(),
        key=lambda entry: entry[1]["points"],
        reverse=True
    )

    if not ranked:
        print("No contributors are registered.")
        return

    for rank, (contributor_id, contributor) in enumerate(ranked, start=1):
        print(
            f"{rank}. {contributor['name']} "
            f"(ID: {contributor_id}) — {contributor['points']} points"
        )


while True:
    print("\n=== E-Waste Rewards Manager ===")
    print("1. Register contributor")
    print("2. Submit e-waste item")
    print("3. Redeem points")
    print("4. Show inventory")
    print("5. Show leaderboard")
    print("6. Exit")

    choice = input("Choose an option: ").strip()

    if choice == "1":
        register_contributor()
    elif choice == "2":
        submit_item()
    elif choice == "3":
        redeem_points()
    elif choice == "4":
        show_inventory()
    elif choice == "5":
        show_leaderboard()
    elif choice == "6":
        print("Program ended.")
        break
    else:
        print("Invalid choice. Enter a number from 1 to 6.")