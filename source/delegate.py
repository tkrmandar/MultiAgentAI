# delegate.py
import time
import threading
import json
from worker import call_model, Employee

class Manager:
    def __init__(self, employees: list[Employee], model: str = "gemma3:4b"):
        self.employees = employees
        self.model = model
        self.history = []     # store task records
        self.logs = []        # simple logging
        self._lock = threading.Lock()

    def log(self, message: str):
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"{ts} - {message}"
        self.logs.append(entry)
        print(f"[LOG] {message}")

    def get_employee(self, specialty: str):
        for e in self.employees:
            if e.specialty == specialty:
                return e
        return None

    def decide_roles(self, task: str) -> list:
        """
        Let the model decide which roles to involve.
        Model must return a JSON list like ["qa"] or ["backend","frontend"].
        """
        prompt = f"""
        You are a project manager.
        You have the following specialists available:
        - backend
        - frontend
        - qa

        Task: "{task}"

        Return ONLY a JSON array of specialties strictly required for this task.
        Allowed values: "backend", "frontend", "qa". everytime You dont need to include all 
        specialists available to perform the task.
        Examples:
        if you think "Task" requires only QA attention then return only ["qa"]
        if you think "Task" requires only frontend attention then return only ["frontend"]
        if you think "Task" requires only backend attention then return only ["backend"]
        if you think "Task" requires only backend and frontend attention then return only["backend","frontend"]
        if you think all should work for this task then return ["backend","frontend","qa"]

        Do not explain. Do not add extra text. Return ONLY JSON.
        """
        resp = call_model(prompt, model=self.model)

        roles = set()
        try:
            # Extract only JSON array if response has extra text
            start = resp.find("[")
            end = resp.rfind("]")
            if start != -1 and end != -1:
                resp = resp[start:end+1]

            arr = json.loads(resp)
            if isinstance(arr, list):
                for a in arr:
                    a = str(a).lower().strip()
                    if a in ["backend", "frontend", "qa"]:
                        roles.add(a)
        except Exception:
            # fallback: safe scan
            if "backend" in resp.lower(): roles.add("backend")
            if "frontend" in resp.lower(): roles.add("frontend")
            if "qa" in resp.lower(): roles.add("qa")

        return list(roles)

    def assign_task(self, task: str) -> str:
        """
        Main orchestration:
          - Ask model which roles are needed
          - Launch each assigned employee concurrently
          - Collect results, aggregate and return
        """
        self.log(f"Manager received task: '{task}'")
        roles = self.decide_roles(task)
        self.log(f"Manager decided to involve: {roles}")

        results = []
        threads = []

        def run_employee(emp: Employee, subtask: str):
            self.log(f"Assigning to {emp.name} ({emp.specialty})")
            r = emp.handle_task(subtask, context={"task": task})
            with self._lock:
                results.append(r)
            self.log(f"{emp.name} completed")

        # start threads for chosen employees
        for role in roles:
            emp = self.get_employee(role)
            if emp:
                t = threading.Thread(target=run_employee, args=(emp, task))
                t.start()
                threads.append(t)
            else:
                self.log(f"No employee found for role: {role}")

        # wait for all to complete
        for t in threads:
            t.join()

        # save to history
        record = {"task": task, "roles": roles, "results": results, "timestamp": time.time()}
        self.history.append(record)

        # aggregate results
        aggregated = self.aggregate_results(results)
        self.log("Manager aggregated results and returning to user")
        return aggregated

    def aggregate_results(self, results: list) -> str:
        """
        Aggregate each employee's result under a header.
        """
        blocks = []
        for r in results:
            blocks.append(f"=== {r['employee']} ({r['specialty']}) ===\n{r['result']}\n")
        return "\n".join(blocks)



# import subprocess

# class Manager:
#     def __init__(self, employees, model="gemma3:4b"):
#         self.employees = employees
#         self.model = model

#     def assign_task(self, task):
#         print(f"[LOG] Manager received task: '{task}'")

#         # Ask AI to classify which employee should handle it
#         decision_prompt = f"""
#         You are a manager. You have employees:
#         - Alice (math)
#         - Bob (text)

#         Classify the following task as 'math' if it is strictly a calculation/math problem,
#         or 'text' if it is anything else. Do NOT solve the task here, only classify.
#         Task: "{task}"
#         Answer ONLY with 'math' or 'text'.
#         """

#         try:
#             OLLAMA_PATH = r"C:\Users\mterkhedkar\AppData\Local\Programs\Ollama\ollama.exe"
            
#             result = subprocess.run(
#                 [OLLAMA_PATH, "run", self.model],
#                 input=decision_prompt,
#                 capture_output=True,
#                 text=True,
#                 encoding="utf-8"
#             )
#             specialty = result.stdout.strip().lower()
#             print(f"[LOG] Manager decided: {specialty}")
#         except Exception as e:
#             return f"Error deciding employee: {str(e)}"

#         # Find the employee and let them handle the task
#         employee = self.get_employee(specialty)
#         if employee:
#             return employee.handle_task(task)
#         else:
#             return f"No suitable employee found for task: {task}"

#     def get_employee(self, specialty):
#         for e in self.employees:
#             if e.specialty == specialty:
#                 return e
#         return None