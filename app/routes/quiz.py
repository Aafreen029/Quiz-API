from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import random
from ..database import get_db
from ..models import Question, QuizResult, User
from ..schemas import QuizOut, QuestionOut, QuizSubmission, QuizResultOut
from ..deps import get_current_user

router = APIRouter(prefix="", tags=["quiz"])

@router.get("/quiz", response_model=QuizOut)
def get_quiz(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # Ensure at least 2 questions exist
    total = db.query(func.count(Question.id)).scalar() or 0
    if total < 2:
        raise HTTPException(status_code=400, detail="Not enough questions to generate a quiz")

    # Fetch all IDs, choose 2 random
    ids = [q.id for q in db.query(Question.id).all()]
    selected_ids = random.sample(ids, 2)

    questions = db.query(Question).filter(Question.id.in_(selected_ids)).all()
    # Hide correct_index in response
    return QuizOut(
        questions=[QuestionOut(id=q.id, text=q.text, options=q.options) for q in questions]
    )

@router.post("/quiz/result", response_model=QuizResultOut)
def submit_quiz(req: QuizSubmission, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not req.answers or len(req.answers) == 0:
        raise HTTPException(status_code=400, detail="Answers list cannot be empty")

    # Fetch questions for submitted ids, validate existence
    answer_map = {}
    question_ids = []
    for item in req.answers:
        if "question_id" not in item:
            raise HTTPException(status_code=400, detail="Each answer must include question_id")
        qid = item["question_id"]
        selected = item.get("selected_index")
        if selected is not None and not isinstance(selected, int):
            raise HTTPException(status_code=400, detail="selected_index must be an integer or null")
        answer_map[qid] = selected
        question_ids.append(qid)

    db_questions = db.query(Question).filter(Question.id.in_(question_ids)).all()
    if len(db_questions) != len(question_ids):
        raise HTTPException(status_code=400, detail="One or more question IDs are invalid")

    correct_answers = []
    score = 0
    total = len(db_questions)

    for q in db_questions:
        correct_idx = q.correct_index
        selected_idx = answer_map[q.id]
        correct_answers.append({"question_id": q.id, "correct_index": correct_idx})
        if selected_idx is not None:
            if selected_idx < 0 or selected_idx >= len(q.options):
                raise HTTPException(status_code=400, detail=f"Answer index out of range for question {q.id}")
            if selected_idx == correct_idx:
                score += 1

    result = QuizResult(
        user_id=user.id,
        question_ids=question_ids,
        answers=[answer_map[qid] for qid in question_ids],
        correct_answers=[item["correct_index"] for item in correct_answers],
        score=score,
    )
    db.add(result)
    db.commit()
    db.refresh(result)

    return QuizResultOut(score=score, total=total, correct_answers=correct_answers)
