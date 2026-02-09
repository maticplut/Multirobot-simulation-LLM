def cell_from_mouse(pos, cell_size):
    mx, my = pos
    return mx // cell_size, my // cell_size

def robot_at(env, x, y):
    return next((r for r in env.robots if r.x == x and r.y == y), None)

def task_at(env, x, y):
    return next((t for t in env.tasks if (not t.completed) and t.x == x and t.y == y), None)

def remove_robot_at(env, x, y):
    r = robot_at(env, x, y)
    if r:
        env.robots.remove(r)
        return True
    return False

def remove_task_at(env, x, y):
    t = task_at(env, x, y)
    if t:
        env.tasks.remove(t)
        return True
    return False

def next_robot_id(env):
    used = {r.id for r in env.robots}
    i = 1
    while f"R{i}" in used:
        i += 1
    return f"R{i}"

def next_task_id(env):
    used = {t.id for t in env.tasks}
    i = 1
    while f"T{i}" in used:
        i += 1
    return f"T{i}"

def world_to_text(env):
    text = f"Grid size: {env.width} x {env.height}\n"

    text += "\nRobots:\n"
    for r in env.robots:
        status = "IDLE" if r.target is None else f"BUSY target: {r.target_id}"
        text += f"- RobotID: {r.id}, pos: ({r.x},{r.y}), status: {status}, queue: {r.queue}\n"

    text += "\nTasks:"
    text_if_no_tasks = text
    text += "\n"
    for t in env.tasks:
        if not t.completed and t.assigned_to is None:
            text += f"- TaskID: {t.id}, pos: ({t.x},{t.y})\n"

    if text == text_if_no_tasks + "\n":
        text = text_if_no_tasks + " None\n"

    text += "\nRobot queues:\n"
    for r in env.robots:
        text += f"- RobotID: {r.id}, queue: {r.queue}\n"

    #print(text)
    return text


def apply_assignments(env, assignments):
    for robot in env.robots:
        if robot.id in assignments:
            robot.target_id = assignments[robot.id]
            
            for task in env.tasks:
                if not task.completed and task.id == robot.target_id:
                    robot.target = (task.x, task.y)
                    task.assigned_to = robot.id
                    break

def apply_plans(env, plans):
    valid = {t.id for t in env.tasks if not t.completed}

    for r in env.robots:
        r.queue = plans.get(r.id, [])
        #print(f"Robot {r.id} new queue: {r.queue}")
        #r.queue = [tid for tid in r.queue if tid in valid]

def all_done(env) -> bool:
    return all(t.completed for t in env.tasks)

def has_open_tasks(env) -> bool:
    return any(not t.completed for t in env.tasks)

def summarize(name, m): # ---> use Metrics
    print(f"{name:10s}  makespan={m.makespan():5d}  avg_completion={m.avg_completion_time():8.2f}  done={len(m.completed_at)}")