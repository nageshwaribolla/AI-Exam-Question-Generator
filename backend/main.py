
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google import genai

# ---------------- CONFIGURATION ----------------

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Use the model name reported by your Gemini API error.
GEMINI_MODEL = "gemini-3.8-flash"

app = FastAPI(
    title="QuizzLab AI Exam Question Generator",
    description="Generate multiple-choice questions using AI",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY
    else None
)


# ---------------- REQUEST MODEL ----------------

class QuizRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=200)
    difficulty: str = "Easy"
    number_of_questions: int = Field(default=10, ge=1, le=20)


# ---------------- HEALTH CHECK ----------------

@app.get("/")
def home():
    return {
        "app": "QuizzLab",
        "status": "running",
        "message": "AI Exam Question Generator API",
    }


@app.get("/health")
def health():
    return {
        "status": "running",
        "api_key_configured": bool(GEMINI_API_KEY),
        "model": GEMINI_MODEL,
    }


# ---------------- AI QUESTION GENERATION ----------------

@app.post("/generate")
def generate_quiz(request: QuizRequest):

    if client is None:
        raise HTTPException(
            status_code=500,
            detail=(
                "Gemini API key is missing. "
                "Add GEMINI_API_KEY to backend/.env."
            ),
        )

    topic = request.topic.strip()
    difficulty = request.difficulty.strip().capitalize()

    if not topic:
        raise HTTPException(
            status_code=400,
            detail="Please enter a topic.",
        )

    if difficulty not in ["Easy", "Medium", "Hard"]:
        raise HTTPException(
            status_code=400,
            detail="Difficulty must be Easy, Medium, or Hard.",
        )

    prompt = f"""
Create exactly {request.number_of_questions} multiple-choice
questions about "{topic}".

Difficulty: {difficulty}

Return ONLY valid JSON using this structure:
{{
  "questions": [
    {{
      "question": "Question text",
      "options": {{
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      }},
      "answer": "A",
      "explanation": "Short explanation of the correct answer"
    }}
  ]
}}

Requirements:
- Generate exactly {request.number_of_questions} questions.
- Every question must have four options: A, B, C, and D.
- Only one option must be correct.
- The answer must be A, B, C, or D.
- Questions must be accurate and relevant to the topic.
- Match the requested difficulty.
- Avoid duplicate questions.
- Return JSON only, without Markdown fences.
"""

    # Retry temporary Gemini service errors.
    response = None
    last_error = None

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "temperature": 0.5,
                },
            )
            break

        except Exception as error:
            last_error = error
            error_text = str(error).upper()

            temporary_error = any(
                code in error_text
                for code in [
                    "503",
                    "UNAVAILABLE",
                    "429",
                    "RESOURCE_EXHAUSTED",
                    "500",
                    "INTERNAL",
                    "502",
                    "504",
                ]
            )

            if not temporary_error:
                print("Gemini error:", type(error).__name__, str(error))
                raise HTTPException(
                    status_code=502,
                    detail=(
                        f"Gemini request failed: "
                        f"{type(error).__name__}: {str(error)[:300]}"
                    ),
                )

            print(
                f"Temporary Gemini error on attempt "
                f"{attempt + 1}/3: {error}"
            )

            if attempt < 2:
                time.sleep(2 ** (attempt + 1))

    if response is None:
        print("Gemini retries exhausted:", last_error)
        raise HTTPException(
            status_code=503,
            detail=(
                "Gemini AI is temporarily busy. "
                "Please wait a minute and try again."
            ),
        )

    # ---------------- VALIDATE AI RESPONSE ----------------

    if not response.text:
        raise HTTPException(
            status_code=502,
            detail="Gemini returned an empty response. Please try again.",
        )

    try:
        result = json.loads(response.text)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=502,
            detail="Gemini returned invalid JSON. Please try again.",
        )

    questions = result.get("questions")

    if not isinstance(questions, list):
        raise HTTPException(
            status_code=502,
            detail="The AI response does not contain a questions list.",
        )

    if len(questions) != request.number_of_questions:
        raise HTTPException(
            status_code=502,
            detail=(
                f"Expected {request.number_of_questions} questions, "
                f"but received {len(questions)}. Please try again."
            ),
        )

    for index, question in enumerate(questions, start=1):

        if not isinstance(question, dict):
            raise HTTPException(
                status_code=502,
                detail=f"Question {index} has an invalid format.",
            )

        required_fields = [
            "question",
            "options",
            "answer",
            "explanation",
        ]

        if not all(field in question for field in required_fields):
            raise HTTPException(
                status_code=502,
                detail=f"Question {index} is missing required fields.",
            )

        options = question["options"]

        if not isinstance(options, dict) or not all(
            key in options for key in ["A", "B", "C", "D"]
        ):
            raise HTTPException(
                status_code=502,
                detail=f"Question {index} must contain four options.",
            )

        if question["answer"] not in ["A", "B", "C", "D"]:
            raise HTTPException(
                status_code=502,
                detail=f"Question {index} has an invalid answer.",
            )

    # ---------------- RETURN QUIZ ----------------

    return {
        "topic": topic,
        "difficulty": difficulty,
        "total_questions": len(questions),
        "questions": questions,
    }
