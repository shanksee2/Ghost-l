"""
GHOST LINK PRO — Configuration Module
Environment-driven configuration for cloud deployment.
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Immutable configuration container."""
    
    # Telegram
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    AUTHORIZED_USER_ID: int = int(os.getenv("AUTHORIZED_USER_ID", "0"))
    
    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8080"))
    
    # Deployment
    BASE_URL: str = os.getenv("BASE_URL", f"http://{HOST}:{PORT}")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Data
    DATA_FILE: str = os.getenv("DATA_FILE", "ghost_victims.json")
    MAX_VICTIMS_MEMORY: int = int(os.getenv("MAX_VICTIMS_MEMORY", "10000"))
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", os.urandom(32).hex())
    
    @classmethod
    def validate(cls) -> None:
        """Validate critical configuration."""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN environment variable is required")
        if cls.AUTHORIZED_USER_ID == 0:
            raise ValueError("AUTHORIZED_USER_ID environment variable is required")
        if not cls.BASE_URL.startswith(("https://", "http://")):
            raise ValueError("BASE_URL must start with http:// or https://")

# Template registry
TEMPLATES = {
    'facebook': {'name': 'Facebook', 'emoji': '📘'},
    'gmail': {'name': 'Gmail', 'emoji': '📧'},
    'instagram': {'name': 'Instagram', 'emoji': '📸'},
    'snapchat': {'name': 'Snapchat', 'emoji': '👻'},
    'tiktok': {'name': 'TikTok', 'emoji': '🎵'},
    'pubg': {'name': 'PUBG Mobile', 'emoji': '🎮'},
}