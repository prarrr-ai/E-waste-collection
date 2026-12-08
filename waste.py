
REWARD_POINTS_PER_KG = {
    "mobile": 10,
    "laptop": 8,
    "battery": 6,
    "charger": 4,
    "cable": 3
}

contributors = {}
inventory = {}
submitted_item_ids = set()


def register_contributor():
    contributor_id = input("Enter contributor ID: ").strip()
    name = input("Enter contributor name: ").strip()

    if not contributor_id or not name:
        print("Contributor ID and name cannot be empty.")
        return

    if contributor_id in contributors:
        print("That contributor is already registered.")
        return

    contributors[contributor_id] = {
        "name": name,
        "points": 0,
        "items": 0
    }
    print(f"Contributor {name} registered.")


def register_item():
    item_id = input("Enter unique item ID: ").strip()

    if not item_id:
        print("Item ID cannot be empty.")
        return

    if item_id in submitted_item_ids:
        print("This item has already been submitted.")
        return

    contributor_id = input("Enter contributor ID: ").strip()

    if contributor_id not in contributors:
        print("Contributor not found. Register the contributor first.")
        return

    category = input("Enter item category: ").strip().lower()

    if category not in REWARD_POINTS_PER_KG:
        print("Unknown category or missing reward table entry.")
        return

    try:
        weight = float(input("Enter item weight in kilograms: "))
    except ValueError:
        print("Weight must be a number.")
        return

    if weight <= 0:
        print("Weight must be greater than zero.")
        return

    points = round(weight * REWARD_POINTS_PER_KG[category])

    inventory[item_id] = {
        "category": category,
        "weight": weight,
        "contributor_id": contributor_id,
        "points": points
    }
    submitted_item_ids.add(item_id)

    contributors[contributor_id]["points"] += points
    contributors[contributor_id]["items"] += 1

    print(f"Item recorded. Reward earned: {points} points.")


def show_inventory():
    print("\n--- Collection Centre Inventory ---")

    if not inventory:
        print("No items have been collected.")
        return

    total_weight = 0

    for item_id, item in inventory.items():
        total_weight += item["weight"]
        contributor_name = contributors[item["contributor_id"]]["name"]

        print(
            f"ID: {item_id} | Category: {item['category']} | "
            f"Weight: {item['weight']:.2f} kg | "
            f"Contributor: {contributor_name} | "
            f"Points: {item['points']}"
        )

    print(f"Total items: {len(inventory)}")
    print(f"Total weight: {total_weight:.2f} kg")


def show_leaderboard():
    print("\n--- Contributor Leaderboard ---")

    if not contributors:
        print("No contributors are registered.")
        return

    ranked_contributors = sorted(
        contributors.values(),
        key=lambda contributor: contributor["points"],
        reverse=True
    )

    for rank, contributor in enumerate(ranked_contributors, start=1):
        print(
            f"{rank}. {contributor['name']} — "
            f"{contributor['points']} points, "
            f"{contributor['items']} items"
        )


while True:
    print("\n=== E-Waste Collection Manager ===")
    print("1. Register contributor")
    print("2. Register e-waste item")
    print("3. Show collection inventory")
    print("4. Show contributor leaderboard")
    print("5. Exit")

    choice = input("Choose an option: ").strip()

    if choice == "1":
        register_contributor()
    elif choice == "2":
        register_item()
    elif choice == "3":
        show_inventory()
    elif choice == "4":
        show_leaderboard()
    elif choice == "5":
        print("Goodbye!")
        break
    else:
        print("Invalid option. Please choose 1–5.")