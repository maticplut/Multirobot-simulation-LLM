import queue
from llm.coordinator import Coordinator


class LLMWorker:
    def __init__(self):
        self.input_queue = queue.Queue()
        self.output_queue = queue.Queue()
        self.coordinator = Coordinator()

    def run(self):
        while True:
            world_text = self.input_queue.get()
            if world_text is None:
                break

            result = self.coordinator.assign_tasks(world_text)
            self.output_queue.put(result)
