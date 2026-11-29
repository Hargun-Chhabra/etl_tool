from timeschedulerinterface import TaskStrategy
class TaskOrchestrator:
    # def __init__(self):
        # self.scheduler = AsyncIOScheduler()

    def add_scheduled_job(self, strategy: TaskStrategy, trigger_config: dict, context: dict):
        # Wrap the strategy.execute in a way that passes the context
        pass
        #Apscheduler logic
        # self.scheduler.add_job(
        #     func=self._run_wrapper, 
        #     trigger=trigger_config['type'], 
        #     args=[strategy, context],
        #     **trigger_config['params']
        # )

    async def _run_wrapper(self, strategy, context):
        await strategy.execute(context)
