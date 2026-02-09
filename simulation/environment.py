class Environment:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.robots = []
        self.tasks = []
        self.event_happened = True

    def step(self):
        self.event_happened = False
        for robot in self.robots:
            #print(f'Robot {robot.id} at ({robot.x}, {robot.y}) stepping towards target {robot.target_id}')
            robot.step()

        self._check_task_completion()
        self._assign_next_from_queue()

    def _check_task_completion(self):
        for robot in self.robots:
            rx, ry = robot.x, robot.y

            for task in self.tasks:

                if task.completed:
                    continue
                if task.x == rx and task.y == ry and task.assigned_to == robot.id:
                    task.completed = True
                    #print(f"Task {task.id} completed by Robot {robot.id}!")
                    robot.target = None
                    self.event_happened = True

    def _assign_next_from_queue(self):
        for r in self.robots:
            if r.target is None and r.queue:
                next_task_id = r.queue.pop(0)

                task = None
                for t in self.tasks:
                    if not t.completed and t.id == next_task_id:
                        task = t
                        break
                if task is None:
                    continue
                r.target = (task.x, task.y)
                r.target_id = task.id
                task.assigned_to = r.id