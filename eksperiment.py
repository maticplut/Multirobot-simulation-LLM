import copy
import random
from dataclasses import dataclass
from typing import Dict, List, Any, Tuple

import pickle

from simulation.environment import Environment
from simulation.robot import Robot
from simulation.task import Task

from llm.coordinator import Coordinator

from setup.functions import *


# --------------------------
# Metrics
# --------------------------

@dataclass
class Metrics:
    completed_at: Dict[str, int]  # task_id -> step index when completed

    def __init__(self):
        self.completed_at = {}

    def update(self, env: Environment, step_idx: int):
        for t in env.tasks:
            if t.completed and t.id not in self.completed_at:
                self.completed_at[t.id] = step_idx

    def makespan(self) -> int:
        return max(self.completed_at.values()) if self.completed_at else 0

    def avg_completion_time(self) -> float:
        if not self.completed_at:
            return 0.0
        return sum(self.completed_at.values()) / len(self.completed_at)

    def completion_ratio(self, total_tasks: int) -> float:
        if total_tasks == 0:
            return 1.0
        return len(self.completed_at) / total_tasks
    
    def print_to_console(self, name: str):
        print(f"{name:10s}  makespan={self.makespan():5d}  avg_completion={self.avg_completion_time():8.2f}  done={len(self.completed_at)}")

    def out_data(self):
        ntasks = [i for i in range(len(self.completed_at)+1)]
        completion_times_list = [self.completed_at[tid] for tid in self.completed_at.keys()]
        completion_times_list.append(0)
        completion_times = sorted(completion_times_list)
        return ntasks, completion_times


# --------------------------
# Helpers
# --------------------------

def manhattan(ax: int, ay: int, bx: int, by: int) -> int:
    return abs(ax - bx) + abs(ay - by)


def clustering_algorithm(env) -> dict:
    """
    Nearest-robot clustering using Manhattan distance.

    Reads:
      env.robots: list of Robot objects with fields: id, x, y
      env.tasks:  list of Task objects with fields: id, x, y, completed
                 optionally: assigned_to

    Returns:
      dict[str, list[str]] mapping robot_id -> ordered queue of task_ids
    """

    def manhattan(ax, ay, bx, by):
        return abs(ax - bx) + abs(ay - by)

    # Prepare robot positions
    robot_pos = {r.id: (r.x, r.y) for r in env.robots}
    queues = {r.id: [] for r in env.robots}

    # Filter open tasks
    open_tasks = []
    for t in env.tasks:
        if getattr(t, "completed", False) and t.assigned_to is not None:
            continue
        open_tasks.append(t)

    if not open_tasks:
        return queues  # all empty

    # 1) Assign each task to nearest robot (cluster)
    clusters = {r.id: [] for r in env.robots}  # robot_id -> list[Task]
    for t in open_tasks:
        best_rid = None
        best_d = 10**9
        for rid, (rx, ry) in robot_pos.items():
            d = manhattan(rx, ry, t.x, t.y)
            if d < best_d:
                best_d = d
                best_rid = rid
        clusters[best_rid].append(t)

    # 2) Within each cluster, build an ordered queue via greedy nearest-neighbor
    for rid, task_list in clusters.items():
        cx, cy = robot_pos[rid]
        remaining = task_list[:]

        while remaining:
            # pick nearest remaining task from current cursor position
            best_t = min(remaining, key=lambda tt: manhattan(cx, cy, tt.x, tt.y))
            queues[rid].append(best_t.id)
            cx, cy = best_t.x, best_t.y
            remaining.remove(best_t)

    return queues

def random_algorithm(env, seed) -> dict:

    """
    Random task assignment.

    Reads:
      env.robots: list of Robot objects with fields: id
      env.tasks:  list of Task objects with fields: id, completed
                 optionally: assigned_to

    Returns:
      dict[str, list[str]] mapping robot_id -> ordered queue of task_ids
    """
    queues = {r.id: [] for r in env.robots}

    random.seed(seed)

    # Filter open tasks
    open_tasks = []
    for t in env.tasks:
        if getattr(t, "completed", False) and t.assigned_to is not None:
            continue
        open_tasks.append(t)

    if not open_tasks:
        return queues  # all empty

    task_ids = [t.id for t in open_tasks]
    random.shuffle(task_ids)

    # Distribute tasks round-robin
    robot_ids = list(queues.keys())

    while task_ids:
        for rid in robot_ids:
            if not task_ids:
                break
            tid = task_ids.pop(0)
            queues[rid].append(tid)

    return queues

def llm_algorithm(env, model='qwen2.5:7B') -> dict:
    coordinator = Coordinator(model=model, timeout=60)
    world_state = world_to_text(env)

    coordinator.assign_tasks(world_state)

    result = coordinator.assign_tasks(world_state)
    output = {}
    if result and "plans" in result:
            output = result

    return output
    



running = True
niter = 20

data = [] 

seeds = random.sample(range(1000), niter)

for iter in range(niter):

    met_random = Metrics()
    met_llm = Metrics()
    met_cluster = Metrics()

    base_env = Environment(width=20, height=20)

    # 3 Robots, 9 Tasks
    base_env.robots.append(Robot("R1", 17, 3))
    base_env.robots.append(Robot("R2", 3, 14))
    base_env.robots.append(Robot("R3", 10, 18))
    base_env.tasks.append(Task("T1", 8, 16))
    base_env.tasks.append(Task("T2", 5, 12))
    base_env.tasks.append(Task("T3", 10, 8))
    base_env.tasks.append(Task("T4", 17, 12))
    base_env.tasks.append(Task("T5", 1, 2))
    base_env.tasks.append(Task("T6", 10, 2))
    base_env.tasks.append(Task("T7", 17, 5))
    base_env.tasks.append(Task("T8", 3, 12))
    base_env.tasks.append(Task("T9", 18, 19))

    env_random = copy.deepcopy(base_env)
    env_llm = copy.deepcopy(base_env)
    env_cluster = copy.deepcopy(base_env)


    print(f"--- Experiment iteration {iter+1}/{niter} ---")
    for step in range(1000):

        # --- LLM klic ---
        if env_llm.event_happened and has_open_tasks(env_llm):
            result = llm_algorithm(env_llm, model='qwen2.5:7B')
            if result and "plans" in result:
                apply_plans(env_llm, result["plans"])
                #print("LLM assignments applied:", result["plans"])

        # --- Random klic ---
        if step == 0:
            rand_plans = random_algorithm(env_random, seed=seeds[iter])
            apply_plans(env_random, rand_plans)
            #print("Random assignments applied:", rand_plans)

        # --- Clustering klic ---
        if step == 0:
            cluster_plans = clustering_algorithm(env_cluster)
            apply_plans(env_cluster, cluster_plans)
            #print("Clustering assignments applied:", cluster_plans)

        # --- simulacija korak ---
        env_random.step()
        env_llm.step()
        env_cluster.step()

        # --- metrike posodobi ---
        met_random.update(env_random, step)
        met_llm.update(env_llm, step)
        met_cluster.update(env_cluster, step)

        if all_done(env_random) and all_done(env_llm) and all_done(env_cluster):
            break

    # --- rezultat izpis ---
    #met_random.print_to_console("RANDOM")
    #met_llm.print_to_console("LLM")
    #met_cluster.print_to_console("CLUSTER")

    ctasks, ctimes_random = met_random.out_data()
    _, ctimes_llm = met_llm.out_data()
    _, ctimes_cluster = met_cluster.out_data()

    dict_entry = {
        "ctasks": ctasks,
        "ctimes_random": ctimes_random,
        "ctimes_llm": ctimes_llm,
        "ctimes_cluster": ctimes_cluster
    }
    data.append(dict_entry)

with open("experiment_data.pkl", "wb") as f:
    pickle.dump(data, f)

