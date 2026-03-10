from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from bson import ObjectId

from app.db.database import get_database
from app.db.models import UserSessionModel, QuestionModel, AnswerRecord
from app.services.adaptive_logic import update_ability, get_next_target_difficulty
from app.services.llm_service import generate_study_plan

router = APIRouter()

class SessionStartRequest(BaseModel):
    student_id: str = "anonymous"

class AnswerSubmissionRequest(BaseModel):
    session_id: str
    question_id: str
    selected_answer: str

@router.post("/session", response_model=UserSessionModel)
async def start_session(req: SessionStartRequest):
    db = get_database()
    new_session = UserSessionModel(student_id=req.student_id)
    
    session_dict = new_session.model_dump(by_alias=True, exclude={"id"})
    result = await db.usersessions.insert_one(session_dict)
    
    new_session.id = str(result.inserted_id)
    return new_session

@router.get("/question/next", response_model=QuestionModel)
async def get_next_question(session_id: str):
    db = get_database()
    
    if not ObjectId.is_valid(session_id):
        raise HTTPException(status_code=400, detail="Invalid session ID")
        
    session_data = await db.usersessions.find_one({"_id": ObjectId(session_id)})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session = UserSessionModel(**session_data)
    
    if not session.is_active:
        raise HTTPException(status_code=400, detail="Session is already completed.")
        
    # Exclude already answered questions
    answered_ids = [ObjectId(record.question_id) for record in session.history]
    
    target_difficulty = get_next_target_difficulty(session.ability_score)
    
    # Getting available questions to find the one closest to current ability
    cursor = db.questions.find({"_id": {"$nin": answered_ids}})
    available_questions = await cursor.to_list(length=100)
    
    if not available_questions:
        # Gracefully handle running out of questions
        await db.usersessions.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {"is_active": False}}
        )
        raise HTTPException(status_code=404, detail="No more questions available. Test complete.")
        
    # Find question closest to targeted difficulty
    best_question = min(
        available_questions, 
        key=lambda q: abs(q["difficulty"] - target_difficulty)
    )
    
    best_question["_id"] = str(best_question["_id"])
    return QuestionModel(**best_question)

@router.post("/answer", response_model=UserSessionModel)
async def submit_answer(req: AnswerSubmissionRequest):
    db = get_database()
    
    if not ObjectId.is_valid(req.session_id) or not ObjectId.is_valid(req.question_id):
        raise HTTPException(status_code=400, detail="Invalid session or question ID")
        
    session_data = await db.usersessions.find_one({"_id": ObjectId(req.session_id)})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session = UserSessionModel(**session_data)
    if not session.is_active:
        raise HTTPException(status_code=400, detail="Session is already completed.")
        
    question_data = await db.questions.find_one({"_id": ObjectId(req.question_id)})
    if not question_data:
        raise HTTPException(status_code=404, detail="Question not found")
        
    is_correct = (req.selected_answer.strip().lower() == question_data["correct_answer"].strip().lower())
    difficulty = question_data["difficulty"]
    topic = question_data.get("topic", "General")
    
    new_ability = update_ability(session.ability_score, difficulty, is_correct)
    
    record = AnswerRecord(
        question_id=str(question_data["_id"]),
        is_correct=is_correct,
        difficulty=difficulty,
        topic=topic
    )
    
    session.history.append(record)
    session.questions_answered += 1
    session.ability_score = new_ability
    
    # End test condition: user answered 5 questions
    if session.questions_answered >= 5:
        session.is_active = False
        
    await db.usersessions.update_one(
        {"_id": ObjectId(req.session_id)},
        {
            "$set": {
                "ability_score": session.ability_score,
                "questions_answered": session.questions_answered,
                "history": [r.model_dump() for r in session.history],
                "is_active": session.is_active
            }
        }
    )
    
    return session

@router.get("/session/{session_id}/plan")
async def get_study_plan(session_id: str):
    db = get_database()
    if not ObjectId.is_valid(session_id):
        raise HTTPException(status_code=400, detail="Invalid session ID")
        
    session_data = await db.usersessions.find_one({"_id": ObjectId(session_id)})
    if not session_data:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session = UserSessionModel(**session_data)
    
    if session.is_active:
        raise HTTPException(status_code=400, detail="Complete the test before requesting a plan.")
        
    plan = await generate_study_plan(session)
    return {
        "session_id": session_id,
        "ability_score": session.ability_score,
        "study_plan": plan
    }
