# Coding service functions
import json
import asyncio
import anyio
from services.ai_service import get_ai_model
from models.coding_models import (
    GenerateCodingPracticeInput,
    GenerateCodingPracticeOutput,
    GeneratedCodingQuestion,
    EvaluateCodingPracticeInput,
    EvaluateCodingPracticeOutput,
)

class CodingService:
    def __init__(self):
        self.ai_model = get_ai_model()

    async def _call_model(self, prompt_text: str) -> str:
        try:
            # Use the recommended async method for generating content
            response = await self.ai_model.generate_content_async(prompt_text)

            # Check for blocked prompt feedback
            if hasattr(response, 'prompt_feedback') and response.prompt_feedback.block_reason:
                raise ValueError(f"AI response blocked due to: {response.prompt_feedback.block_reason}")

            # Build text from parts, checking candidates as a fallback
            text_parts = []
            try:
                text_parts = [part.text for part in response.parts]
            except (ValueError, AttributeError):
                # Fallback to candidates if .parts is not available or causes an error
                if hasattr(response, 'candidates') and response.candidates:
                    for candidate in response.candidates:
                        if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                            for part in candidate.content.parts:
                                if hasattr(part, 'text'):
                                    text_parts.append(part.text)

            if not text_parts:
                raise ValueError("AI response is empty or invalid.")

            return "".join(text_parts).strip()

        except Exception as e:
            print(f"A critical error occurred in _call_model: {e}")
            # Re-raise the original exception to be handled by the calling function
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
                
                # Use a more robust approach for JSON parsing
                import re
                
                # First, try to fix obvious syntax errors
                # Fix trailing commas before closing brackets/braces
                json_str = re.sub(r',\s*(\]|\})', r'\1', json_str)
                
                # Fix missing commas between objects in arrays
                json_str = re.sub(r'}\s*\{', '}, {', json_str)
                
                # Try to parse with the basic fixes
                try:
                    return json.loads(json_str)
                except json.JSONDecodeError:
                    pass
                
                # If still failing, try more aggressive fixes
                # Fix missing commas after values before new properties
                json_str = re.sub(r'([a-zA-Z0-9._-]+)\s*\n\s*"', r'\1,\n"', json_str)
                json_str = re.sub(r'(true|false|null)\s*\n\s*"', r'\1,\n"', json_str)
                json_str = re.sub(r'(\])\s*\n\s*"', r'\1,\n"', json_str)
                json_str = re.sub(r'(\})\s*\n\s*"', r'\1,\n"', json_str)
                
                # Fix missing commas after strings before new properties
                lines = json_str.split('\n')
                for i in range(len(lines) - 1):
                    line = lines[i].rstrip()
                    next_line = lines[i + 1].strip()
                    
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

    async def _generate_single_question(self, topic: str, level: str) -> GeneratedCodingQuestion:
        prompt_text = f"""You are a computer science educator. Generate a single coding practice question in JSON format for:
    Topic: {topic}
    Difficulty: {level}

    Provide the following fields in a JSON object:
    - 'type' (string): Always 'coding'
    - 'question' (string): The coding question
    - 'exampleInput' (string): Example input
    - 'exampleOutput' (string): Expected output for the example input
    - 'constraints' (array of strings): List of constraints
    - 'hints' (array of strings): 2-3 hints for solving the problem

    Format your response as a valid JSON object. Ensure all strings are properly escaped.

    Example format:
    {{
      "type": "coding",
      "question": "Write a function that adds two numbers.",
      "exampleInput": "2, 3",
      "exampleOutput": "5",
      "constraints": ["1 <= a, b <= 1000"],
      "hints": ["Think about basic arithmetic operations", "Consider edge cases"]
    }}
"""
        for attempt in range(3):
            try:
                response_text = await self._call_model(prompt_text)
                data = self._extract_json(response_text)
                return GeneratedCodingQuestion(**data)
            except Exception as e:
                if attempt == 2:
                    raise RuntimeError(f"AI failed to generate a coding question: {e}")
                await asyncio.sleep(1)
        raise RuntimeError("Failed to generate a question after multiple attempts.")

    async def generate_coding_practice(self, input_data: GenerateCodingPracticeInput) -> GenerateCodingPracticeOutput:
        tasks = [self._generate_single_question(input_data.topic, input_data.level) for _ in range(5)]
        
        try:
            questions = await asyncio.gather(*tasks)
            return GenerateCodingPracticeOutput(questions=questions)
        except RuntimeError as e:
            raise RuntimeError(f"AI failed to generate coding questions: {e}")

    async def evaluate_coding_practice(self, input_data: EvaluateCodingPracticeInput) -> EvaluateCodingPracticeOutput:
        prompt_text = f"""You are a strict computer science professor. Evaluate this code and respond with valid JSON only.

CRITICAL: 
- Ensure your JSON is perfectly formatted with proper commas between all elements
- Escape all newlines in string values as \\n (not actual newlines)
- Keep feedback concise but informative (under 200 characters)

Provide these exact fields:
- isCorrect: boolean (true if code works correctly, false otherwise)
- feedback: string (brief evaluation, escape newlines as \\n)
- score: integer (0-10, where 10 is perfect)
- suggestions: string (specific suggestions for improvement, escape newlines as \\n)

Example format:
{{
  "isCorrect": true,
  "feedback": "Code correctly implements solution with good structure.",
  "score": 8,
  "suggestions": "Consider adding error handling for edge cases."
}}

Question:
{input_data.question}

User's Code:
{input_data.userCode}

Generate only valid JSON, no additional text."""
        try:
            data = self._extract_json(await self._call_model(prompt_text))
            return EvaluateCodingPracticeOutput(**data)
        except Exception as e:
            raise RuntimeError(f"Coding evaluation failed: {e}")
