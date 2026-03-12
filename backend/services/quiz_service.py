# Quiz service functions
import json
import random
import asyncio
import anyio
from typing import List, Any, Optional
from services.ai_service import get_ai_model
from models.quiz_models import (
    GeneratePersonalizedQuizInput,
    GeneratePersonalizedQuizOutput,
    MCQQuestion,
    EvaluateQuizInput,
    EvaluateQuizOutput,
    Evaluation,
)

class QuizService:
    def __init__(self):
        self.ai_model = get_ai_model()

    async def _call_model(self, prompt_text: str) -> str:
        try:
            if hasattr(self.ai_model, 'generate_content_async'):
                response = await self.ai_model.generate_content_async(prompt_text)
            else:
                def _task():
                    return self.ai_model.generate_content(prompt_text)
                response = await anyio.to_thread.run_sync(_task)

            if hasattr(response, 'text') and response.text:
                return response.text.strip()
            
            full_response = []
            if hasattr(response, 'candidates') and response.candidates:
                for candidate in response.candidates:
                    if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                        for part in candidate.content.parts:
                            if hasattr(part, 'text'):
                                full_response.append(part.text)
            
            if full_response:
                return " ".join(full_response).strip()

            raise ValueError("No valid response text found in AI model output.")

        except Exception as e:
            # Log the error for debugging
            print(f"Error in _call_model: {e}")
            # Re-raise the exception to be handled by the caller
            raise

    @staticmethod
    def _extract_json(response_text: str) -> dict:
        text = response_text.strip()
        
        if "```json" in text:
            text = text.split("```json")[1].strip()
            if "```" in text:
                text = text.split("```")[0].strip()
        elif "```" in text:
            parts = text.split("```")
            text = parts[1].strip() if len(parts) > 1 else parts[0].strip()

        text = text.strip('`').strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            # If direct parsing fails, try to find and repair the JSON object
            try:
                start = text.find('{')
                end = text.rfind('}') + 1
                if start == -1 or end <= start:
                    raise ValueError("No JSON object found in response.")

                json_str = text[start:end]
                
                import re
                
                # First, fix trailing commas
                json_str = re.sub(r',\s*(\]|\})', r'\1', json_str)
                
                # Fix missing commas between question objects in arrays (the main issue)
                # This handles the case where } is followed by { without a comma
                json_str = re.sub(r'}\s*\{', '}, {', json_str)
                
                # Fix missing commas after closing brackets before new objects
                json_str = re.sub(r']\s*\{', '], {', json_str)
                
                # Try to parse with these basic fixes
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass
                
                # More aggressive fixes for line-by-line missing commas
                lines = json_str.split('\n')
                for i in range(len(lines) - 1):
                    line = lines[i].rstrip()
                    next_line = lines[i + 1].strip()
                    
                    # Skip empty lines
                    if not line.strip():
                        continue
                    
                    # Check if current line ends with a value and next line starts with a property
                    if (line.endswith('"') or line.endswith('true') or line.endswith('false') or 
                        line.endswith('null') or re.match(r'.*\d$', line)) and next_line.startswith('"'):
                        if not line.endswith(','):
                            lines[i] = line + ','
                
                json_str = '\n'.join(lines)
                
                # Final attempt to parse
                return json.loads(json_str)
            except Exception as e:
                raise ValueError(f"Failed to parse JSON response after attempting repairs: {e}\nOriginal text: {text[:500]}...")

    async def generate_personalized_quiz(self, input_data: GeneratePersonalizedQuizInput) -> GeneratePersonalizedQuizOutput:
        study_log = input_data.studyLog
        num_questions = 20  # Align with frontend request

        mcq_prompt = f"""You are an expert educator. Based on the study log below, generate a valid JSON object with a 'questions' array containing exactly {num_questions} multiple-choice questions. 

CRITICAL: 
- Ensure your JSON is perfectly formatted with proper commas between all elements
- Escape all newlines in strings as \\n (not actual newlines)
- Each question object must be separated by commas
- No trailing comma after the last question

Each question must have:
- 'type': 'mcq'
- 'question': string (the question text, escape newlines as \\n)
- 'options': array of exactly 4 strings (the answer choices)
- 'answer': integer index (0-3) indicating the correct option

Example format:
{{
  "questions": [
    {{
      "type": "mcq",
      "question": "What is the capital of France?",
      "options": ["London", "Berlin", "Paris", "Madrid"],
      "answer": 2
    }},
    {{
      "type": "mcq", 
      "question": "What is 2+2?",
      "options": ["3", "4", "5", "6"],
      "answer": 1
    }}
  ]
}}

Study Log:
{study_log}

Generate exactly {num_questions} questions. Ensure proper JSON syntax with commas between all array elements and object properties."""
        
        mcqs = await self._generate_questions(mcq_prompt, num_questions, MCQQuestion)
        return GeneratePersonalizedQuizOutput(questions=mcqs)

    async def _generate_questions(self, prompt_text: str, expected_count: int, model_cls: Any) -> List[Any]:
        for attempt in range(3):
            try:
                data = self._extract_json(await self._call_model(prompt_text))
                questions_raw = data.get("questions", [])
                
                if len(questions_raw) >= expected_count:
                    # Validate and return exact number of questions
                    questions = [model_cls(**q) for q in questions_raw[:expected_count]]
                    return questions
            except Exception as e:
                # Check if it's a quota error
                if "quota" in str(e).lower() or "429" in str(e):
                    print(f"API quota exceeded, using fallback questions: {e}")
                    return self._generate_fallback_questions(expected_count, model_cls)
                elif attempt == 2:
                    # Fallback: Generate simple questions if AI fails completely
                    print(f"AI quiz generation failed, using fallback: {e}")
                    return self._generate_fallback_questions(expected_count, model_cls)
                await asyncio.sleep(1)
        raise RuntimeError(f"Generation failed after multiple attempts for {expected_count} questions.")
    
    def _generate_fallback_questions(self, count: int, model_cls: Any) -> List[Any]:
        """Generate simple fallback questions when AI fails"""
        fallback_questions = [
            {
                "type": "mcq",
                "question": "What is the primary purpose of variables in programming?",
                "options": ["To store data values", "To create loops", "To define functions", "To import modules"],
                "answer": 0
            },
            {
                "type": "mcq", 
                "question": "Which data type is used to store whole numbers in Python?",
                "options": ["float", "string", "integer", "boolean"],
                "answer": 2
            },
            {
                "type": "mcq",
                "question": "What is the correct syntax for a for loop in Python?",
                "options": ["for i in range(5):", "for i = 1 to 5:", "for i <= 5:", "loop for i in 5:"],
                "answer": 0
            },
            {
                "type": "mcq",
                "question": "Which keyword is used to define a function in Python?",
                "options": ["function", "define", "def", "func"],
                "answer": 2
            },
            {
                "type": "mcq",
                "question": "What is the output of print(2 + 3 * 2) in Python?",
                "options": ["10", "8", "12", "7"],
                "answer": 0
            }
        ]
        
        # Repeat questions if we need more
        questions = []
        for i in range(count):
            questions.append(model_cls(**fallback_questions[i % len(fallback_questions)]))
        
        return questions

    async def evaluate_quiz(self, input_data: EvaluateQuizInput) -> EvaluateQuizOutput:
        questions = input_data.questions
        answers = input_data.answers
        feedback: List[Optional[Evaluation]] = [None] * len(questions)
        
        for i, qd in enumerate(questions):
            qtype = qd.get("type")
            ans = answers[i] if i < len(answers) else None
            if qtype == "mcq":
                mcq = MCQQuestion(**qd)
                correct = mcq.answer == ans
                feedback[i] = Evaluation(
                    isCorrect=correct,
                    feedback="Correct! ✅" if correct else f"Incorrect ❌. Correct answer: {mcq.options[mcq.answer]}",
                    score=10 if correct else 0,
                )
        
        final_feedback = [fb if fb else Evaluation(isCorrect=False, feedback="Evaluation missing.", score=0) for fb in feedback]
        total_score = sum(fb.score for fb in final_feedback)
        overall_percentage = round((total_score / (len(questions) * 10)) * 100) if questions else 0
        
        return EvaluateQuizOutput(
            individualFeedback=final_feedback, 
            overallScore=overall_percentage, 
            suggestions="Great job! Keep practicing to reinforce your knowledge."
        )