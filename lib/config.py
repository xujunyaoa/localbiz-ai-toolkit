"""Configuration management"""
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))


def get_env(key: str, default: str = "") -> str:
    return os.getenv(key, os.getenv(key.lower(), default))


# AI Config
AI_PROVIDER = get_env("AI_PROVIDER", "openai")
OPENAI_API_KEY = get_env("OPENAI_API_KEY", "")
OPENAI_BASE_URL = get_env("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = get_env("OPENAI_MODEL", "gpt-4o-mini")

# Supabase (not used in local mode)
SUPABASE_URL = get_env("SUPABASE_URL", "")
SUPABASE_KEY = get_env("SUPABASE_KEY", "")

# Admin
ADMIN_PASSWORD = get_env("ADMIN_PASSWORD", "admin123")
