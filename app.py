import asyncio
import signal
from dotenv import load_dotenv
from src.utils.logger import Logger
from src.router.scheduler_router import scheduler_router


load_dotenv()

logger = Logger.setup()

class Application:
    def __init__(self):
        self.running = True
        
    async def initialize_services(self):
        """Initialize required services"""
        logger.info("🔧 Initializing services...")
        try:
            await scheduler_router.initialize()
            logger.info("✅ Services initialization completed")
        except Exception as e:
            logger.error(f"❌ Error initializing services: {e}", exc_info=True)
            raise
    
    async def shutdown_services(self):
        """Shutdown all services"""
        logger.info("🛑 Shutting down services...")
        try:
            await scheduler_router.stop()
            logger.info("✅ Services shutdown completed")
        except Exception as e:
            logger.error(f"❌ Error stopping scheduler: {e}", exc_info=True)
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            logger.info(f"⚠️  Received signal {signum}, initiating graceful shutdown...")
            self.running = False
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def run(self):
        """Run the application"""
        try:
            # Setup signal handlers
            self.setup_signal_handlers()
            
            # Initialize services
            await self.initialize_services()
            
            logger.info("🚀 Starting Scheduler Application...")
            
            # Start scheduler
            await scheduler_router.start()
            
            logger.info("📊 Application is running. Press Ctrl+C to stop.")
            logger.info("⏰ Next scheduled run: Daily at 23:00")
            
            # Keep the application running
            while self.running:
                await asyncio.sleep(1)
            
        except Exception as e:
            logger.error(f"❌ Application error: {e}", exc_info=True)
        finally:
            await self.shutdown_services()

async def main():
    """Main entry point"""
    app_instance = Application()
    await app_instance.run()

if __name__ == "__main__":
    logger.info("=" * 80)
    logger.info("🎯 Starting Scheduled Service")
    logger.info("📅 Schedule: Daily at 23:00 + Immediate execution on startup")
    logger.info("=" * 80)
    asyncio.run(main())
