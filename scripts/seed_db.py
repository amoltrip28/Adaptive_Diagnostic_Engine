import asyncio
import os
import sys
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Ensure we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.models import QuestionModel

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "adaptive_engine_db"

# 20 Sample GRE-style Questions ranging from 0.1 to 1.0 difficulty
QUESTIONS = [
    {
        "text": "What is the result of 5 * 6?",
        "options": ["30", "25", "35", "20"],
        "correct_answer": "30",
        "difficulty": 0.1,
        "topic": "Algebra",
        "tags": ["Arithmetic", "Basics"]
    },
    {
        "text": "Which of the following is an antonym for 'Cacophony'?",
        "options": ["Harmony", "Noise", "Racket", "Discord"],
        "correct_answer": "Harmony",
        "difficulty": 0.2,
        "topic": "Vocabulary",
        "tags": ["Antonyms", "Verbal"]
    },
    {
        "text": "If 3x - 5 = 16, what is the value of x?",
        "options": ["7", "6", "5", "8"],
        "correct_answer": "7",
        "difficulty": 0.3,
        "topic": "Algebra",
        "tags": ["Linear Equations", "Math"]
    },
    {
        "text": "Identify the meaning of the word 'Ephemeral'.",
        "options": ["Short-lived", "Permanent", "Glowing", "Dangerous"],
        "correct_answer": "Short-lived",
        "difficulty": 0.4,
        "topic": "Vocabulary",
        "tags": ["Definitions", "Verbal"]
    },
    {
        "text": "The price of a coat is reduced by 20%. If the new price is $80, what was the original price?",
        "options": ["$100", "$96", "$120", "$90"],
        "correct_answer": "$100",
        "difficulty": 0.45,
        "topic": "Algebra",
        "tags": ["Percentages", "Word Problem"]
    },
    {
        "text": "Which word is a synonym for 'Obfuscate'?",
        "options": ["Clarify", "Confuse", "Enhance", "Demonstrate"],
        "correct_answer": "Confuse",
        "difficulty": 0.5,
        "topic": "Vocabulary",
        "tags": ["Synonyms", "Verbal"]
    },
    {
        "text": "What is the area of a circle with a circumference of 10π?",
        "options": ["25π", "100π", "10π", "50π"],
        "correct_answer": "25π",
        "difficulty": 0.55,
        "topic": "Geometry",
        "tags": ["Formulas", "Math"]
    },
    {
        "text": "Choose the word most similar to 'Meticulous'.",
        "options": ["Sloppy", "Careful", "Hasty", "Angry"],
        "correct_answer": "Careful",
        "difficulty": 0.6,
        "topic": "Vocabulary",
        "tags": ["Synonyms", "Verbal"]
    },
    {
        "text": "If x^2 - 7x + 12 = 0, what are the possible values of x?",
        "options": ["3, 4", "-3, -4", "2, 6", "-2, -6"],
        "correct_answer": "3, 4",
        "difficulty": 0.65,
        "topic": "Algebra",
        "tags": ["Quadratic Equations", "Math"]
    },
    {
        "text": "What does 'Sycophant' mean?",
        "options": ["A flatterer", "A leader", "A musician", "A disease"],
        "correct_answer": "A flatterer",
        "difficulty": 0.7,
        "topic": "Vocabulary",
        "tags": ["Definitions", "Verbal"]
    },
    {
        "text": "A triangle has sides of length 3, 4, and x. Which of the following could be x?",
        "options": ["1", "5", "7", "8"],
        "correct_answer": "5",
        "difficulty": 0.75,
        "topic": "Geometry",
        "tags": ["Triangle Inequality", "Math"]
    },
    {
        "text": "Find the word most opposite in meaning to 'Alacrity'.",
        "options": ["Sluggishness", "Eagerness", "Clarity", "Confusion"],
        "correct_answer": "Sluggishness",
        "difficulty": 0.8,
        "topic": "Vocabulary",
        "tags": ["Antonyms", "Verbal"]
    },
    {
        "text": "If a regular hexagon has a side length of 4, what is its area?",
        "options": ["24√3", "12√3", "18√3", "36√3"],
        "correct_answer": "24√3",
        "difficulty": 0.82,
        "topic": "Geometry",
        "tags": ["Polygons", "Math"]
    },
    {
        "text": "What is the meaning of 'Pernicious'?",
        "options": ["Harmful", "Helpful", "Slow", "Valuable"],
        "correct_answer": "Harmful",
        "difficulty": 0.85,
        "topic": "Vocabulary",
        "tags": ["Definitions", "Verbal"]
    },
    {
        "text": "A jar contains 4 red, 5 green, and 6 blue marbles. Two marbles are drawn at random without replacement. What is the probability that both are green?",
        "options": ["2/21", "1/9", "5/21", "20/225"],
        "correct_answer": "2/21",
        "difficulty": 0.88,
        "topic": "Probability",
        "tags": ["Combinatorics", "Math"]
    },
    {
        "text": "Which word is closest in meaning to 'Enervate'?",
        "options": ["Weaken", "Energize", "Announce", "Conceal"],
        "correct_answer": "Weaken",
        "difficulty": 0.9,
        "topic": "Vocabulary",
        "tags": ["Synonyms", "Verbal"]
    },
    {
        "text": "If log(x) + log(y) = 2 and x - y = 15, find x (assuming x and y are positive integers).",
        "options": ["20", "25", "30", "40"],
        "correct_answer": "20",
        "difficulty": 0.92,
        "topic": "Algebra",
        "tags": ["Logarithms", "Math"]
    },
    {
        "text": "Identify the antonym for 'Lugubrious'.",
        "options": ["Cheerful", "Sorrowful", "Heavy", "Luminous"],
        "correct_answer": "Cheerful",
        "difficulty": 0.95,
        "topic": "Vocabulary",
        "tags": ["Antonyms", "Verbal"]
    },
    {
        "text": "A sequence is defined by a_n = (a_{n-1})^2 - 1. If a_1 = 2, what is a_4?",
        "options": ["63", "8", "3", "3968"],
        "correct_answer": "3968",
        "difficulty": 0.98,
        "topic": "Algebra",
        "tags": ["Sequences", "Math"]
    },
    {
        "text": "Which term describes 'Esoteric'?",
        "options": ["Understood by few", "Commonplace", "Beautiful", "Dangerous"],
        "correct_answer": "Understood by few",
        "difficulty": 1.0,
        "topic": "Vocabulary",
        "tags": ["Definitions", "Verbal"]
    }
]

async def seed():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db.questions
    
    # Check if questions already exist
    count = await collection.count_documents({})
    if count > 0:
        print(f"Database already contains {count} questions. Dropping them for a fresh seed.")
        await collection.drop()
    
    result = await collection.insert_many(QUESTIONS)
    print(f"Successfully seeded {len(result.inserted_ids)} questions into {DB_NAME}.questions collection.")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed())
