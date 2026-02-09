class Task:
    def __init__(self, task_id, x, y):
        self.id = task_id 
        self.x = x
        self.y = y
        self.completed = False
        self.assigned_to = None
