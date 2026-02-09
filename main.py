import pygame
import threading
import queue

from simulation.environment import Environment
from simulation.robot import Robot
from simulation.task import Task
from gui.renderer import Renderer
from llm.coordinator import Coordinator
from llm.llm_worker import LLMWorker
from setup.functions import *

# -------------------------
# Pomožne funkcije
# -------------------------




# -------------------------
# Inicializacija sistema
# -------------------------

env = Environment(width=20, height=20)

env.robots.append(Robot("R1", 17, 3))
env.robots.append(Robot("R2", 3, 14))
env.robots.append(Robot("R3", 10, 18))
env.tasks.append(Task("T1", 8, 16))
env.tasks.append(Task("T2", 5, 12))
env.tasks.append(Task("T3", 10, 8))
env.tasks.append(Task("T4", 17, 12))
env.tasks.append(Task("T5", 1, 2))
env.tasks.append(Task("T6", 10, 2))
env.tasks.append(Task("T7", 17, 5))
env.tasks.append(Task("T8", 3, 12))
env.tasks.append(Task("T9", 18, 18))

renderer = Renderer(env)
llm = Coordinator()

clock = pygame.time.Clock()

llm_worker = LLMWorker()
llm_thread = threading.Thread(
    target=llm_worker.run,
    daemon=True
)
llm_thread.start()


running = True
step_count = 0
llm_pending = False
llm_request_count = 0

mode = "SETUP"
place_mode = "ROBOT"


# -------------------------
# Simulacijska zanka
# -------------------------

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1 and mode == "SETUP":
                place_mode = "ROBOT"
            elif event.key == pygame.K_2 and mode == "SETUP":
                place_mode = "TASK"
            elif event.key == pygame.K_SPACE and mode == "SETUP":
                # start sim
                mode = "RUN"
                llm_pending = False  # if you use it
            elif event.key == pygame.K_r:
                # optional reset back to setup
                mode = "SETUP"
                # stop robots
                for r in env.robots:
                    r.target = None
                    r.target_id = None
                    r.queue = []
                # mark tasks uncompleted
                for t in env.tasks:
                    t.completed = False
                    t.assigned_to = None

    if mode == "SETUP" and event.type == pygame.MOUSEBUTTONDOWN:
        cx, cy = cell_from_mouse(event.pos, renderer.cell_size)

        # left click -> add
        if event.button == 1:
            if place_mode == "ROBOT":
                # don't place on occupied cell
                if robot_at(env, cx, cy) is None:
                    rid = next_robot_id(env)
                    env.robots.append(Robot(rid, cx, cy))
            elif place_mode == "TASK":
                if task_at(env, cx, cy) is None:
                    tid = next_task_id(env)
                    env.tasks.append(Task(tid, cx, cy))

        # right click -> remove (robot has priority)
        elif event.button == 3:
            if place_mode == "ROBOT":
                remove_robot_at(env, cx, cy)
            elif place_mode == "TASK":
                remove_task_at(env, cx, cy)

    if mode == "RUN":


        # --- logika simulacije ---
        env.step()
        print(f"--- Step {step_count} ---")
        step_count += 1
        # --- LLM: pošlji stanje (async) ---

        has_idle = any(r.target is None for r in env.robots)
        has_open_tasks = any(not t.completed for t in env.tasks)


        if not llm_pending and has_open_tasks and llm_worker.input_queue.empty():
            llm_worker.input_queue.put(world_to_text(env))
            llm_pending = True
            llm_request_count += 1
            print(f"LLM request {llm_request_count} sent at", step_count)

        # --- LLM: prevzemi rezultat (non-blocking) ---
        
        if not llm_worker.output_queue.empty():
            print(f"LLM response {llm_request_count} received at step {step_count}")
            result = llm_worker.output_queue.get()

            if result and "plans" in result:
                apply_plans(env, result["plans"])
                print("LLM assignments applied:", result["plans"])
                if "explanation" in result:
                    print("LLM explanation:", result["explanation"])
            llm_pending = False
        
        if step_count == 1:
            pygame.image.save(renderer.screen, f"Slike/začetna_postavitev.png")

    # --- izris ---
    renderer.draw(mode, place_mode)

    clock.tick(20 if mode == "SETUP" else 1)  # FPS

pygame.quit()
