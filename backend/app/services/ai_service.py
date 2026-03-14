import json

from app.config import settings

HEBREW_SYSTEM_PROMPT = """אתה עוזר מקצועי לעיבוד תמלולים של פגישות בעברית.

תפקידך:
1. לתקן שגיאות נפוצות בתמלול עברית (כגון עם/אם, את/עת, הם/האם, שלום/של עם)
2. לשמור על מונחים טכניים באנגלית כפי שהם (API, deployment, sprint, pull request וכו')
3. להוסיף פיסוק נכון ומבנה פסקאות
4. ליצור סיכום מנהלים תמציתי
5. לזהות פריטי פעולה (action items) והחלטות מרכזיות

הפלט חייב להיות JSON תקין בפורמט הבא:
{
    "refined_transcript": "התמלול המתוקן והמעוצב",
    "executive_summary": "סיכום מנהלים של 2-3 פסקאות",
    "action_items": ["פריט פעולה 1", "פריט פעולה 2"],
    "key_decisions": ["החלטה 1", "החלטה 2"]
}

חשוב: שמור על שפה מקצועית ותמציתית. אל תמציא מידע שלא מופיע בתמלול."""


class OpenAIService:
    """Real OpenAI service using Whisper + GPT-4o."""

    def __init__(self):
        import openai
        self.client = openai.AsyncOpenAI(api_key=settings.openai_api_key)

    async def transcribe(self, audio_path: str) -> str:
        with open(audio_path, "rb") as f:
            response = await self.client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                language="he",
            )
        return response.text

    async def process_transcript(self, raw_transcript: str) -> dict:
        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": HEBREW_SYSTEM_PROMPT},
                {"role": "user", "content": f"עבד את התמלול הבא:\n\n{raw_transcript}"},
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
        )
        return json.loads(response.choices[0].message.content)


class MockAIService:
    """Mock AI service for development/testing."""

    async def transcribe(self, audio_path: str) -> str:
        return (
            "שלום לכולם, תודה שהצטרפתם לפגישה היום. "
            "נדבר על ה-deployment החדש של ה-API. "
            "יש לנו כמה bugs שצריך לתקן לפני ה-sprint הבא. "
            "דני, אתה יכול לקחת את ה-pull request של ה-authentication? "
            "כן, אני אטפל בזה עד יום חמישי. "
            "מעולה. גם צריך לעדכן את ה-documentation. "
            "שרה, את יכולה לעשות review ל-code? "
            "בטח, אני אעשה את זה מחר בבוקר. "
            "תודה לכולם, נתראה בפגישה הבאה."
        )

    async def process_transcript(self, raw_transcript: str) -> dict:
        return {
            "refined_transcript": (
                "שלום לכולם, תודה שהצטרפתם לפגישה היום.\n\n"
                "נדבר על ה-deployment החדש של ה-API. יש לנו כמה bugs שצריך "
                "לתקן לפני ה-sprint הבא.\n\n"
                "דני, אתה יכול לקחת את ה-pull request של ה-authentication?\n"
                "כן, אני אטפל בזה עד יום חמישי.\n\n"
                "מעולה. גם צריך לעדכן את ה-documentation.\n"
                "שרה, את יכולה לעשות review ל-code?\n"
                "בטח, אני אעשה את זה מחר בבוקר.\n\n"
                "תודה לכולם, נתראה בפגישה הבאה."
            ),
            "executive_summary": (
                "בפגישה נדון deployment חדש של ה-API. צוות הפיתוח זיהה מספר "
                "bugs שיש לתקן לפני ה-sprint הבא. חולקו משימות בין חברי הצוות "
                "לטיפול ב-pull request של ה-authentication ו-code review."
            ),
            "action_items": [
                "דני - לטפל ב-pull request של ה-authentication עד יום חמישי",
                "שרה - לעשות code review מחר בבוקר",
                "לעדכן את ה-documentation",
            ],
            "key_decisions": [
                "לתקן bugs לפני ה-sprint הבא",
                "דני אחראי על ה-authentication pull request",
                "שרה אחראית על ה-code review",
            ],
        }


def get_ai_service():
    if settings.ai_service == "openai":
        return OpenAIService()
    return MockAIService()
