from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from .database import Base, engine
from .routes import auth, questions, quiz

app = FastAPI(title="Quiz Service")


Base.metadata.create_all(bind=engine)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=500,content={"error": "Internal Server Error", "detail": "Unexpected error occurred"},)

app.include_router(auth.router)
app.include_router(questions.router)
app.include_router(quiz.router)

