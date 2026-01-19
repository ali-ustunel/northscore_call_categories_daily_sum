import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from src.service.postgre_service import postgre_service
from src.utils.logger import Logger

logger = Logger.setup()


class SchedulerRouter:
    """
    Router for managing scheduled tasks using APScheduler
    Runs daily at 23:00 Istanbul time and immediately on startup
    """
    
    def __init__(self):
        self.scheduler = None
        self.is_running = False
        self.postgre_service = postgre_service
        
    def _create_scheduler(self) -> AsyncIOScheduler:
        """Create and configure APScheduler instance"""
        scheduler = AsyncIOScheduler(
            timezone="Europe/Istanbul",
            job_defaults={
                'coalesce': False,
                'max_instances': 1,
                'misfire_grace_time': 300  # 5 minutes grace period
            }
        )
        return scheduler
    
    async def _daily_job(self):
        """
        Job function that will be executed daily at 23:00
        This is where your business logic will go
        """
        try:
            logger.info("🔄 Scheduled daily job triggered")
            logger.info(f"⏰ Execution time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # TODO: Buraya iş mantığınızı ekleyeceksiniz
            # Örnek: await self.postgre_service.process_data()
            
            logger.info("✅ Scheduled daily job completed successfully")
            
        except Exception as e:
            logger.error(f"❌ Error in scheduled daily job: {e}", exc_info=True)
    
    async def initialize(self):
        """Initialize the scheduler and services"""
        logger.info("Initializing Scheduler Router...")
        
        try:
            # Initialize PostgreSQL service
            await self.postgre_service.initialize()
            
            # Create scheduler
            self.scheduler = self._create_scheduler()
            
            # Add job with cron trigger - runs daily at 23:00
            self.scheduler.add_job(
                self._daily_job,
                trigger=CronTrigger(hour=23, minute=0, timezone="Europe/Istanbul"),
                id='daily_job',
                name='Daily Process - 23:00',
                replace_existing=True,
            )
            
            logger.info("Scheduler Router initialized successfully")
            logger.info("📅 Job scheduled: Daily Process - Every day at 23:00")
            
        except Exception as e:
            logger.error(f"Error initializing Scheduler Router: {e}", exc_info=True)
            raise
    
    async def start(self):
        """Start the scheduler"""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        try:
            logger.info("=" * 80)
            logger.info("🚀 Starting APScheduler...")
            logger.info("=" * 80)
            
            # Start scheduler
            self.scheduler.start()
            self.is_running = True
            
            logger.info("✅ APScheduler started successfully")
            logger.info("📋 Scheduled Jobs:")
            
            # Log all scheduled jobs
            for job in self.scheduler.get_jobs():
                next_run = job.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if job.next_run_time else 'N/A'
                logger.info(f"  - {job.name} (ID: {job.id})")
                logger.info(f"    Next run: {next_run}")
            
            logger.info("=" * 80)
            
            # Run the job immediately on startup
            logger.info("🔥 Running initial process (immediate execution)...")
            await self._daily_job()
            
        except Exception as e:
            logger.error(f"Error starting scheduler: {e}", exc_info=True)
            self.is_running = False
            raise
    
    async def stop(self):
        """Stop the scheduler"""
        if not self.is_running:
            logger.warning("Scheduler is not running")
            return
        
        try:
            logger.info("=" * 80)
            logger.info("🛑 Stopping APScheduler...")
            logger.info("=" * 80)
            
            if self.scheduler:
                self.scheduler.shutdown(wait=True)
                self.is_running = False
                
            # Close PostgreSQL service
            await self.postgre_service.close()
            
            logger.info("✅ APScheduler stopped successfully")
            logger.info("=" * 80)
            
        except Exception as e:
            logger.error(f"Error stopping scheduler: {e}", exc_info=True)
            raise
    
    def get_status(self) -> dict:
        """Get scheduler status"""
        if not self.scheduler:
            return {"status": "not_initialized"}
        
        jobs_info = []
        for job in self.scheduler.get_jobs():
            jobs_info.append({
                "id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None,
            })
        
        return {
            "status": "running" if self.is_running else "stopped",
            "jobs": jobs_info,
        }


# Global scheduler router instance
scheduler_router = SchedulerRouter()

