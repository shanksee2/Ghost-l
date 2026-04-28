"""
GHOST LINK PRO — Main Entry Point
Dual-process runner: FastAPI + Telegram Bot
"""

import asyncio
import logging
import sys
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from config import Config
from web_server import app as fastapi_app
from bot_handler import build_application

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

async def run_bot():
    """Run Telegram bot in background."""
    application = build_application()
    
    await application.initialize()
    await application.start()
    
    logger.info("🤖 Telegram Bot started")
    
    # Run polling
    await application.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    
    # Keep running
    while True:
        await asyncio.sleep(3600)

async def run_web_server():
    """Run FastAPI server."""
    config = uvicorn.Config(
        fastapi_app,
        host=Config.HOST,
        port=Config.PORT,
        log_level="info",
        access_log=False
    )
    server = uvicorn.Server(config)
    await server.serve()

async def main():
    """Main async entry point."""
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    
    logger.info("🕷️ Ghost Link Pro v2.0 — Starting...")
    logger.info(f"🌐 Web Server: http://{Config.HOST}:{Config.PORT}")
    logger.info(f"🔗 Base URL: {Config.BASE_URL}")
    
    # Run both services concurrently
    await asyncio.gather(
        run_web_server(),
        run_bot(),
        return_exceptions=True
    )

if __name__ == "__main__":
    # Import Update here to avoid circular import
    from telegram import Update
    asyncio.run(main())