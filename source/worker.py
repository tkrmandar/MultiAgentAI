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
        Returns a dict with employee name, specialty, and raw result text.
        """
        if self.specialty == "backend":
            prompt = f"""
            You are {self.name}, a backend engineer expert in Spring Boot.
            Task: {task}

            STRICT INSTRUCTIONS:
            1. ONLY output valid Java Spring Boot code.
            2. Include a concise @RestController class exposing an endpoint that returns JSON.
            3. Provide a service class ONLY if explicitly mentioned in the task.
            4. Provide business logic methods ONLY if explicitly mentioned in the task.
            5. Provide a DTO class ONLY if explicitly mentioned in the task.
            6. Provide database query methods ONLY if explicitly mentioned in the task.
            7. If no specifications are mentioned (service, database, DTO), create a simple Spring Boot controller that fulfills the task.
            8. Do NOT include explanations, notes, commentary, markdown, or any text outside the code.
            9. Do not add extra descriptive text or examples; provide raw code ONLY.
            """

        elif self.specialty == "frontend":
            prompt = f"""
            You are {self.name}, a React frontend developer.
            Task: {task}

            STRICT INSTRUCTIONS:
            1. ONLY output valid React code.
            2. Include a concise React functional component.
            3. Use hooks and functional components ONLY.
            4. Include JSX and CSS-in-JS styling ONLY if explicitly mentioned in the task.
            5. Provide HTML code ONLY if explicitly mentioned in the task.
            6. Provide JavaScript code ONLY if explicitly mentioned in the task.
            7. Provide CSS code ONLY if explicitly mentioned in the task.
            8. If no specifications are mentioned, create a simple React component that fulfills the task.
            9. Do NOT include explanations, notes, commentary, markdown, or any text outside the code.
            10. Do not add extra descriptive text or examples; provide raw code ONLY.
            """

        elif self.specialty == "qa":
            prompt = f"""
            You are {self.name}, a QA engineer.
            Task: {task}

            STRICT INSTRUCTIONS:
            1. ONLY produce a numbered list of plain textual test cases.
            2. Do NOT include code, pseudo-code, explanations, notes, or commentary.
            3. Format strictly as:
            1. ...
            2. ...
            3. ...
            """

        else:
            prompt = f"""
            You are {self.name}, specialty: {self.specialty}.
            Task: {task}

            STRICT INSTRUCTIONS:
            1. Provide only the core output relevant to the task.
            2. Do NOT include explanations, notes, commentary, or any extra text.
            """

        result_text = call_model(prompt, model=self.model)
        return {"employee": self.name, "specialty": self.specialty, "result": result_text}
