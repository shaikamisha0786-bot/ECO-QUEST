# game_data.py

QUIZ_QUESTIONS = {
    "Level 1": {
        "Which of these is a plant?": "Tree",
        "What do plants need to grow?": "Water",
        "Where do we put waste paper?": "Recycling bin",
        "What animal lives in the sea?": "Fish",
        "Why is it important to turn off the lights?": "Saves energy"
    },
    "Level 2": {
        "How long does it take for a plastic bottle to decompose?": "Hundreds of years",
        "What is a carbon footprint?": "The amount of carbon released by an activity",
        "What is the process of turning old materials into new ones?": "Recycling",
        "How can we save water at home?": "Turn off the tap when brushing teeth",
        "Which gas do plants absorb from the air?": "Carbon dioxide"
    },
    "Level 3": {
        "What is the main cause of the greenhouse effect?": "Carbon emissions",
        "What does 'biodegradable' mean?": "Breaks down naturally",
        "What are fossil fuels?": "Natural gas, coal, and oil",
        "What is the practice of planting different crops in the same area?": "Crop rotation",
        "What is the term for a species that is at risk of extinction?": "Endangered"
    }
}

CHALLENGES = {
    "Level 1": {
        "Tree Hugger": {
            "description": "Find and identify three different types of trees.",
            "points": 20,
            "unlock_points": 0
        },
        "Water Saver": {
            "description": "Turn off the water while brushing your teeth for a week.",
            "points": 30,
            "unlock_points": 20
        },
        "Recycling Hero": {
            "description": "Sort the recycling for your household for one day.",
            "points": 40,
            "unlock_points": 50
        }
    },
    "Level 2": {
        "Waste Warrior": {
            "description": "Create a compost pile with food scraps.",
            "points": 50,
            "unlock_points": 100
        },
        "Energy Monitor": {
            "description": "Unplug electronics when they are not in use for a day.",
            "points": 60,
            "unlock_points": 150
        },
        "Localvore": {
            "description": "Eat a meal made entirely from locally sourced ingredients.",
            "points": 70,
            "unlock_points": 200
        }
    },
    "Level 3": {
        "Eco-Activist": {
            "description": "Organize a small-scale community cleanup event.",
            "points": 100,
            "unlock_points": 300
        },
        "Carbon Counter": {
            "description": "Calculate your family's carbon footprint for a week.",
            "points": 120,
            "unlock_points": 400
        },
        "Sustainable Shopper": {
            "description": "Use only reusable bags and containers for all shopping trips for one week.",
            "points": 150,
            "unlock_points": 500
        }
    }
}

ACHIEVEMENTS = {
    "Eco-Cadet": {
        "description": "Answer one quiz question correctly.",
        "points_threshold": None
    },
    "Green Thumb": {
        "description": "Complete the 'Plant a Seed' minigame.",
        "points_threshold": None
    },
    "Eco-Warrior": {
        "description": "Complete three challenges.",
        "points_threshold": None
    },
    "Point Collector": {
        "description": "Reach 100 points.",
        "points_threshold": 100
    },
    "Master of Nature": {
        "description": "Complete three mini-games.",
        "points_threshold": None
    }
}

MINIGAMES = {
    "Level 1": ["Plant a Seed", "Recycling Puzzle"],
    "Level 2": ["River Cleanup", "Recycling Puzzle"],
    "Level 3": ["Eco-Runner", "River Cleanup"]
}

# Data for Mini-Games
SEED_SOWER_DATA = {
    "Soil": "🌿",
    "Water": "💧",
    "Sunlight": "☀️"
}

RIVER_CLEANUP_RECYCLABLE_ITEMS = {
    "Plastic bottle": "🥤",
    "Soda can": "🥫",
    "Glass bottle": "🍾"
}

RIVER_CLEANUP_NON_RECYCLABLE_ITEMS = {
    "Old tire": "⚫",
    "Boot": "🥾",
    "Plastic bag": "🛍️"
}

RECYCLING_CATEGORIES = {
    "Plastic": ["🥤", "🧴"],
    "Paper": ["🗞️", "📦"],
    "Glass": ["🍾", "🥛"]
}

RECYCLING_PUZZLE_POINTS = 10

ECO_RUNNER_DATA = {
    "Obstacles": {
        "Pollution": "🏭",
        "Litter": "🗑️"
    },
    "Collectables": {
        "Leaf": "🍃",
        "Flower": "🌸"
    },
    "Points_per_collectible": 10,
    "Points_lost_per_obstacle": -15
}

# Default user data structure for new students
DEFAULT_USER_DATA = {
    'password': '',
    'points': 0,
    'level': 'Level 1',
    'unlocked_achievements': [],
    'completed_challenges': [],
    'minigame_completions': [],
    'quiz_questions_asked': [],
    'correct_quiz_answers': 0
}

# Teacher credentials
TEACHER_DATA = {
    'teacher1': 'password123',
    'teacher2': 'securepass'
}