from timebased.timeschedulerinterface import TaskStrategy
from app.processors.csv_processors import process_info
from utils import csvutils
class CSVProcessTask(TaskStrategy):
    async def execute(self, context: dict):
        # Call your existing app.processors.csv_processors.process_info
        await process_info(context['client_id'], context['file'], context['steps'])
        # await process_info()
        pass


