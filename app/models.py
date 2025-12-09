from sqlalchemy import Column, Integer, String,Boolean, ForeignKey, JSON

from .database import Base

from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False) 
    
class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, index=True)
    text = Column(String, nullable=False)
    options = Column(JSON, nullable=False)  
    correct_index = Column(Integer, nullable=False)  
    
class QuizResult(Base):
    __tablename__ = "quiz_results"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_ids = Column(JSON, nullable=False)     
    answers = Column(JSON, nullable=False)        
    correct_answers = Column(JSON, nullable=False)  
    score = Column(Integer, nullable=False)
    
    user = relationship("User")