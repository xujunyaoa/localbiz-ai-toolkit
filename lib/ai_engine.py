"""AI engine - supports OpenAI API"""
import httpx
from lib.config import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL

AI_PROMPTS = {
    "promo": """You are a professional local business marketing copywriter. Generate {platform} promotional copy for the following business.

Business Info:
- Name: {store_name}
- Industry: {industry}
- City: {city}
- Address: {address}
- Phone: {phone}
- Promotion: {activity}
- Features: {feature}
- Style: {style}

Requirements:
1. Generate 3 different style variations
2. Each with a headline and body text
3. Match {platform} content style and tone
4. Include relevant emojis and hashtags
5. Highlight unique selling points
6. Natural, engaging language that sounds human-written
7. Include a clear call-to-action

Output 3 variations labeled "Option 1", "Option 2", "Option 3".""",

    "review": """You are a professional customer service expert. Generate {platform} review reply for a {review_type} review.

Business Name: {store_name}

Requirements:
1. Generate 3 different reply variations
2. Professional, warm, and genuine tone
3. For negative reviews: apologize sincerely and offer a solution
4. For positive reviews: express gratitude and invite them back
5. Keep it concise but heartfelt
6. Include the business name naturally

Output 3 variations labeled "Option 1", "Option 2", "Option 3".""",

    "activity": """You are a professional event planning expert. Create a complete {activity_type} plan.

Business Info:
- Name: {store_name}
- Industry: {industry}
- City: {city}
- Discount: {discount}
- Prizes/Giveaways: {prize_list}

Requirements:
1. Structure: Pre-event, Event Day, Follow-up phases
2. List specific actionable tasks for each phase
3. Include budget items and estimates
4. Consider both online and offline marketing
5. Include social media strategy
6. Be specific and practical, not generic

Output with clear structure and bullet points.""",

    "slogan": """You are a creative copywriter. Generate catchy slogans for this business.

Business Info:
- Name: {store_name}
- Industry: {industry}
- City: {city}

Requirements:
1. Generate 8 different slogans
2. Short and memorable (under 8 words)
3. Easy to say and remember
4. Highlight the business's unique value
5. Mix of styles: professional, playful, clever, heartfelt
6. Use wordplay or alliteration where appropriate

Output 8 slogans, one per line.""",

    "calendar": """You are a social media strategist. Create a {days}-day content calendar for {platform}.

Business Info:
- Name: {store_name}
- Industry: {industry}
- City: {city}

Requirements:
1. Plan {days} days of content
2. Each day: content type, title idea, best posting time
3. Mix content types: behind-the-scenes, product showcase, customer stories, tips, promos
4. Titles should be catchy and platform-appropriate
5. Include relevant hashtag suggestions
6. Consider weekday vs weekend content differences

Output as a table with columns: Day, Date, Content Type, Title, Best Time, Hashtags.""",

    "scripts": """You are a community engagement expert. Generate {script_type} scripts for {scene}.

Business Info:
- Name: {store_name}
- Industry: {industry}
- City: {city}
- Promotion: {activity}

Requirements:
1. Generate 3 different variations
2. Natural, conversational tone (like a real person wrote it)
3. Appropriate for {script_type} context
4. Include emojis naturally
5. Clear call-to-action
6. Warm and authentic, not salesy

Output 3 variations labeled "Option 1", "Option 2", "Option 3".""",
}


def get_ai_config() -> dict:
    """Get AI config from database first, then env vars"""
    try:
        from lib.database import get_setting
        api_key = get_setting("openai_api_key", "") or OPENAI_API_KEY
        base_url = get_setting("openai_base_url", "") or OPENAI_BASE_URL
        model = get_setting("openai_model", "") or OPENAI_MODEL
        timeout = int(get_setting("ai_timeout", "60"))
    except Exception:
        api_key = OPENAI_API_KEY
        base_url = OPENAI_BASE_URL
        model = OPENAI_MODEL
        timeout = 60
    return {"api_key": api_key, "base_url": base_url, "model": model, "timeout": timeout}


def build_prompt(tool_type: str, params: dict) -> str:
    template = AI_PROMPTS.get(tool_type, "")
    if not template:
        return ""
    try:
        return template.format(**params)
    except KeyError:
        return template


def call_openai(prompt: str) -> tuple[bool, str, str]:
    config = get_ai_config()
    api_key = config["api_key"]
    base_url = config["base_url"].rstrip("/")
    model = config["model"]
    timeout = config["timeout"]

    if not api_key:
        return False, "", "OpenAI API Key not configured"

    url = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a professional local business marketing consultant. Respond in English."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.8,
        "max_tokens": 2000,
    }

    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return True, content, ""
    except httpx.TimeoutException:
        return False, "", "OpenAI API request timeout (60s)"
    except httpx.HTTPStatusError as e:
        return False, "", f"OpenAI API error: {e.response.status_code}"
    except Exception as e:
        return False, "", f"OpenAI error: {str(e)}"


def generate_with_ai(tool_type: str, params: dict) -> tuple[bool, str, str]:
    prompt = build_prompt(tool_type, params)
    if not prompt:
        return False, "", "Unknown tool type"
    return call_openai(prompt)


def is_ai_configured() -> bool:
    config = get_ai_config()
    return bool(config["api_key"])
