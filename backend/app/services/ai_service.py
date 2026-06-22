import logging
import json
import time
from openai import AsyncOpenAI
from app.config import settings

logger = logging.getLogger(__name__)


class FeedbackResult:
    def __init__(self, roast: str, highlights: list[dict], score: int, points: int, model: str, time_ms: int):
        self.roast = roast
        self.highlights = highlights
        self.score = max(0, min(100, score))
        self.leaderboard_points = points
        self.ai_model_used = model
        self.processing_time_ms = time_ms


def compute_points(score: int) -> int:
    if score >= 90:
        return 100
    elif score >= 70:
        return 75
    elif score >= 50:
        return 50
    else:
        return 25


def build_prompt(repo_data: dict) -> str:
    file_summaries = "\n\n".join(
        f"### {f['path']}\n```\n{f['content'][:2000]}\n```"
        for f in repo_data.get("files", [])
    )
    return f"""You are a brutally honest but fair senior software engineer reviewing a student's GitHub repository.

Repository: {repo_data.get('full_name')}
Language: {repo_data.get('language', 'Unknown')}
Description: {repo_data.get('description', 'No description')}

File tree (first 50):
{chr(10).join(repo_data.get('file_tree', [])[:50])}

Key files:
{file_summaries}

Provide a code review in this EXACT JSON format (no markdown, pure JSON):
{{
  "roast": "A 2-4 paragraph brutally honest critique. Be specific about what's bad — mention actual file names, function names, patterns. Be harsh but professional. Make it sting but be constructive.",
  "highlights": [
    {{"title": "Short highlight title", "description": "Specific praise for what they did well, with file/function references"}},
    {{"title": "Another strength", "description": "Another specific praise"}}
  ],
  "score": 75
}}

Rules:
- roast: critique specific bad patterns you see. Reference actual code/files.
- highlights: 1-3 specific things done well. Reference actual code/files. Be specific.
- score: integer 0-100 based on code quality, structure, tests, documentation, naming conventions
- Return ONLY the JSON object, no other text"""


async def generate_feedback(repo_data: dict) -> FeedbackResult:
    client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    prompt = build_prompt(repo_data)
    start_time = time.monotonic()

    response = await client.chat.completions.create(
        model=settings.OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a brutally honest senior software engineer. Always respond with valid JSON only.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
        max_tokens=2000,
        response_format={"type": "json_object"},
    )

    elapsed_ms = int((time.monotonic() - start_time) * 1000)
    content = response.choices[0].message.content or ""

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        import re
        json_match = re.search(r"\{.*\}", content, re.DOTALL)
        if json_match:
            parsed = json.loads(json_match.group())
        else:
            raise ValueError("AI returned invalid JSON response")

    score = int(parsed.get("score", 50))
    points = compute_points(score)
    return FeedbackResult(
        roast=parsed.get("roast", ""),
        highlights=parsed.get("highlights", []),
        score=score,
        points=points,
        model=settings.OPENAI_MODEL,
        time_ms=elapsed_ms,
    )
