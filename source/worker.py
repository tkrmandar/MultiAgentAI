import subprocess
import shutil
from typing import Optional

DEFAULT_MODEL = "llama2"

def call_model(prompt: str, model: str = DEFAULT_MODEL, timeout: int = 60) -> str:
    """
    Call local Ollama model and return text output.
    Returns a string with stdout or an error message.
    """
    if shutil.which(r"C:\Users\mterkhedkar\AppData\Local\Programs\Ollama\ollama.exe") is None:
        return "Error: 'ollama' executable not found in PATH. Please add it or use full path."

    try:
        OLLAMA_PATH = r"C:\Users\mterkhedkar\AppData\Local\Programs\Ollama\ollama.exe"
        proc = subprocess.run(
            [OLLAMA_PATH, "run", model],
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout
        )
        out = proc.stdout.strip()
        if out:
            return out
        return proc.stderr.strip() or ""
    except Exception as e:
        return f"Error calling model: {e}"

class Employee:
    def __init__(self, name: str, specialty: str, model: str = DEFAULT_MODEL):
        self.name = name
        self.specialty = specialty
        self.model = model

    def handle_task(self, task: str, context: Optional[dict] = None) -> dict:
        """
        Build a role-specific prompt and call the model.
        Returns a dict with employee name, specialty and raw result text.
        """
        if self.specialty == "backend":
            prompt = f"""
            You are {self.name}, a backend engineer expert in Spring Boot.
            Task: {task}

            ONLY output valid Java Spring Boot code:
            - A concise @RestController class exposing an endpoint that returns JSON.
            - A DTO class if required.
            DO NOT include explanations, notes, markdown, or commentary. Only raw Java code.
            """
        elif self.specialty == "frontend":
            prompt = f"""
            You are {self.name}, a React frontend developer.
            Task: {task}

            ONLY output valid React code:
            - A concise React functional component.
            DO NOT include explanations, notes, markdown, or commentary. Only raw React code.
            """
        elif self.specialty == "qa":
            prompt = f"""
            You are {self.name}, a QA engineer.
            Task: {task}

            ONLY produce a numbered list of plain textual test cases.
            Do NOT include code or pseudo-code.
            Format:
            1. ...
            2. ...
            3. ...
            """
        else:
            prompt = f"You are {self.name}, specialty: {self.specialty}. Task: {task}\nProvide only the core output without explanation."

        result_text = call_model(prompt, model=self.model)
        return {"employee": self.name, "specialty": self.specialty, "result": result_text}
