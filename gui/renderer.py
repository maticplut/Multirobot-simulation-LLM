import pygame

class Renderer:
    def __init__(self, env, cell_size=30):
        pygame.init()
        self.env = env
        self.cell_size = cell_size
        self.screen = pygame.display.set_mode(
            (env.width * cell_size, env.height * cell_size)
        )
        # Create a surface for the grid and draw it once
        self.grid_surface = pygame.Surface((env.width * cell_size, env.height * cell_size))
        self.grid_surface.fill((255, 255, 255))
        self._draw_grid_to_surface()

    def draw(self, mode, place_mode):
        self.screen.blit(self.grid_surface, (0, 0))
        self.draw_tasks()
        self.draw_robots()
        self.draw_ui(mode, place_mode)
        pygame.display.flip()

    def draw_ui(self, mode, place_mode):
        font = pygame.font.SysFont(None, 24)
        text = font.render(f"Mode: {mode} | Place: {place_mode} | 1=Robot 2=Task SPACE=Start RMB=Remove", True, (0,0,0))
        self.screen.blit(text, (5, 5))

    def _draw_grid_to_surface(self):
        for x in range(self.env.width):
            for y in range(self.env.height):
                rect = pygame.Rect(
                    x * self.cell_size,
                    y * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )
                pygame.draw.rect(self.grid_surface, (200, 200, 200), rect, 1)

    def draw_tasks(self):
        for task in self.env.tasks:
            center_x = task.x * self.cell_size + self.cell_size // 2
            center_y = task.y * self.cell_size + self.cell_size // 2

            color = (0, 255, 0) if not task.completed else (40, 100, 100)
            pygame.draw.circle(self.screen, color, (center_x, center_y), self.cell_size // 2)
            # Draw task name
            font = pygame.font.Font(None, 25)
            text = font.render(task.id, True, (0, 0, 0))
            self.screen.blit(text, (center_x - 10, center_y + 15))

    def draw_robots(self):
        for robot in self.env.robots:
            center_x = robot.x * self.cell_size + self.cell_size // 2
            center_y = robot.y * self.cell_size + self.cell_size // 2
            pygame.draw.circle(self.screen, (255, 0, 0), (center_x, center_y), self.cell_size // 3)
            # Draw robot name
            font = pygame.font.Font(None, 25)
            text = font.render(robot.id, True, (0, 0, 0))
            self.screen.blit(text, (center_x - 10, center_y - 25))
