from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Question
from ..schemas import QuestionCreate, QuestionUpdate, QuestionAdminOut
from ..deps import require_admin

router = APIRouter(prefix="/questions", tags=["questions"])

@router.post("", response_model=QuestionAdminOut, status_code=201)
def create_question(req: QuestionCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    if req.correct_index >= len(req.options):
        raise HTTPException(status_code=400, detail="correct_index must be within options range")
    q = Question(text=req.text, options=req.options, correct_index=req.correct_index)
    db.add(q)
    db.commit()
    db.refresh(q)
    return q

@router.get("", response_model=List[QuestionAdminOut])
def list_questions(db: Session = Depends(get_db), admin=Depends(require_admin)):
    return db.query(Question).order_by(Question.id.desc()).all()

@router.get("/{qid}", response_model=QuestionAdminOut)
def get_question(qid: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    q = db.query(Question).filter(Question.id == qid).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return q

@router.put("/{qid}", response_model=QuestionAdminOut)
def update_question(qid: int, req: QuestionUpdate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    q = db.query(Question).filter(Question.id == qid).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")

    if req.text is not None:
        q.text = req.text
    if req.options is not None:
        q.options = req.options
        # ensure correct_index still valid if options changed
        if q.correct_index >= len(q.options):
            raise HTTPException(status_code=400, detail="Existing correct_index out of range after options update")
    if req.correct_index is not None:
        if req.correct_index >= len(q.options):
            raise HTTPException(status_code=400, detail="correct_index must be within options range")
        q.correct_index = req.correct_index

    db.commit()
    db.refresh(q)
    return q

@router.delete("/{qid}", status_code=204)
def delete_question(qid: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    q = db.query(Question).filter(Question.id == qid).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    db.delete(q)
    db.commit()
    return
