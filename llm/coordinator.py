import requests
import json


class Coordinator:
    def __init__(self, model="qwen2.5:7b", timeout=30):
        self.url = "http://localhost:11434/api/generate"
        self.model = model
        self.timeout = timeout

    def assign_tasks(self, world_state_text):
        prompt = self._build_prompt(world_state_text)

        response = requests.post(
            self.url,
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            },
            timeout=self.timeout
        )

        text = response.json()["response"]
        return self._parse_response(text)

    def _build_prompt(self, world_state_text):
        return f"""
You are a multi-robot coordination agent.

YOUR TASK:
- Minimize the total time to complete all tasks, take travel time into account.
- Minimize the distance traveled by robots.
- Update the task queues for each robot accordingly.
- You MUST assign all open tasks to robots.


CRITICAL RULES:
- Use ONLY the "TaskID"s listed under "Tasks:".
- If there are NO open tasks, return empty queues for all robots.
- Provide an ORDERED QUEUE (first "TaskID" is the next task to execute).


World state:
{world_state_text}

Return JSON in exactly this format:
{{
  "plans": {{
    "RobotID": ["TaskID1", "TaskID2", "TaskID3"]
  }},
  "explanation": "short explanation of the plan"
}}
"""

    def _parse_response(self, text):
        try:
            json_start = text.find("{")
            json_end = text.rfind("}") + 1
            json_text = text[json_start:json_end]

            return json.loads(json_text)
        except Exception as e:
            print("LLM parsing failed:", e)
            return None
