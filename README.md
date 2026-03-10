# AI-Driven Adaptive Diagnostic Engine

A 1-Dimension Adaptive Testing Prototype based on Item Response Theory (IRT). Built with Python, FastAPI, and MongoDB.

## Features
- **Phase 1: Data Modeling**: Seedable MongoDB database of 20 GRE-style questions with varying difficulty scaled from 0.1 to 1.0. 
- **Phase 2: Adaptive Algorithm**: Dynamically selects the next question based on the user's estimated ability, updating the ability score using a 1PL Rasch Model.
- **Phase 3: AI Insights**: Uses OpenAI's API to generate a personalized 3-step study plan tailored to the student's weaknesses after test completion.

## Project Structure
- `app/main.py`: Application entrypoint.
- `app/api/endpoints.py`: All core endpoints handling test logic.
- `app/services/adaptive_logic.py`: Mathematics for the IRT Logic and Ability tuning.
- `app/services/llm_service.py`: Generates the actionable AI study plan using OpenAI.
- `app/db/`: MongoDB configuration and Pydantic models.
- `scripts/seed_db.py`: Script to seed questions.

## Setup Instructions

### Prerequisites
- Python 3.9+
- MongoDB (Running locally on `mongodb://localhost:27017` or an Atlas URI)
- OpenAI API Key (For Phase 3)

### Installation
1. Navigate to the project directory:
   ```bash
   cd adaptive_engine
   ```
2. Create and activate a Virtual Environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure Environment Variables:
   - Copy the `.env.example` file to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Update your `MONGO_URI` if necessary and populate `OPENAI_API_KEY`.

### Running the Application

1. **Seed the database** (run once to load the 20 test questions):
   ```bash
   python scripts/seed_db.py
   ```
2. **Start the API Server**:
   ```bash
   uvicorn app.main:app --reload
   ```
3. Visit the Swagger documentation to interact with the API: **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**

---

## The Adaptive Algorithm Logic
The algorithm relies on the **1-Parameter Logistic (1PL) Rasch Model** from Item Response Theory (IRT).

1. **Starting Point**: A student starts with a baseline `ability_score` of 0.5.
2. **Probability Calculation**: For any given question, the probability `P` of a correct answer is calculated based on the difference between the user's current ability and the question's difficulty. Given the [0.1, 1.0] bounded range, a scaling factor is applied to make the logit curve appropriately steep.
3. **Updating Ability**: The system updates the ability using a learning rate method:
   ```python
   new_ability = current_ability + learning_rate * (actual_score - expected_probability)
   ```
   If the student gets it right, `actual_score` is 1, causing a positive delta. If wrong, the score is 0, causing a negative delta.
4. **Next Question Selection**: The algorithm attempts to serve a question whose difficulty most closely matches the user's current ability score, maximizing the information gained per question.

---

## API Documentation
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/session` | Start a new test session. Returns `session_id`. |
| `GET` | `/api/question/next?session_id=...` | Fetches the next best question adapted to current ability. |
| `POST` | `/api/answer` | Submits an answer, updates ability, and records history. |
| `GET` | `/api/session/{session_id}/plan` | Ends the test and fetches an AI-generated study plan based on missed topics. |

---

## AI Log
*How AI tools were used during development:*
- **Design & Architecture**: Used AI to quickly scaffold the FastAPI directory structure and Motor integration patterns. AI excels at providing clean boilerplate code, saving initial setup time.
- **Algorithm Generation**: AI was used to draft the initial implementation of the IRT 1PL mathematical logic.
- **Challenges**:
  - Validating ObjectIds with Pydantic v2 is notably tricky. AI sometimes defaults to deprecated `__get_validators__` syntax for PyObjectId from Pydantic v1. Prompting for strictly Pydantic v2 `__get_pydantic_core_schema__` solutions was necessary.
  - Ensuring the MongoDB `motor_asyncio` connection was safely handled without creating race conditions. Validating AI generations ensured connection lifespans were executed cleanly using FastAPI's `@asynccontextmanager`.
