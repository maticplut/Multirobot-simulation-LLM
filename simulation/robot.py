class Robot:
    def __init__(self, robot_id, x, y):
        self.id = robot_id
        self.x = x
        self.y = y
        self.target = None
        self.target_id = None
        self.queue = []

    def step(self):
        if self.target:
            self.move_towards_target_manhattan()

    def move_towards_target(self):
        tx, ty = self.target
        if self.x < tx:
            self.x += 1
        elif self.x > tx:
            self.x -= 1

        if self.y < ty:
            self.y += 1
        elif self.y > ty:
            self.y -= 1
        
    def move_towards_target_manhattan(self):
        tx, ty = self.target

        dx = tx - self.x
        dy = ty - self.y
        # Move in ONE axis only (Manhattan)
        if dx != 0 and abs(dx) >= abs(dy):
            self.x += 1 if dx > 0 else -1
        elif dy != 0 and abs(dy) > abs(dx):
            self.y += 1 if dy > 0 else -1