import time
import threading
import json
import random
from worker import call_model, Employee

class Manager:
    def __init__(self, employees: list[Employee], model: str = "gemma3:4b", name: str = "Subodh"):
        self.employees = employees
        self.model = model
        self.history = []     # store task records
        self.logs = []        # conversation logs
        self._lock = threading.Lock()
        self.name = name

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
        You are a project manager responsible for assigning tasks to specialists.  

        Available specialists:
        - backend: builds and maintains backend services, APIs, database logic, and server-side code.
        - frontend: builds and maintains user interfaces, forms, React components, and web pages.
        - qa: writes test cases, validates forms, workflows, and ensures overall quality.

        Task: "{task}"

        Assign ONLY the specialists strictly required for this task according to the following rules:

        1. If the task is purely about testing, creating test scenarios, or quality assurance, assign ONLY the 'qa' role.
        2. If the task involves creating backend services, APIs, databases, or server logic, assign the 'backend' role.
        3. If the task involves building UI, forms, React components, or frontend logic, assign the 'frontend' role.
        4. If the task involves both backend and frontend development, assign BOTH 'backend' and 'frontend' roles.
        6. Avoid assigning any role that is not strictly required for the task.
        7. Return ONLY a JSON array of specialties. Allowed values: "backend", "frontend", "qa".
        8. Make the assignment precise; do not include roles unnecessarily.

        Example outputs:
        - For a QA-only task: ["qa"]
        - For a frontend form development task: ["frontend", "qa"]
        - For a backend service development task: ["backend", "qa"]
        - For a full-stack feature development task: ["backend", "frontend", "qa"]
        """

        resp = call_model(prompt, model=self.model)

        roles = set()
        try:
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

        # Conversational manager intro
        self.log(f"{self.name} (Manager): Hello team, we have a new assignment — \"{task}\"")

        roles = self.decide_roles(task)
        if not roles:
            self.log(f"{self.name} (Manager): Hmm, looks like no one is specifically required for this. I'll take note.")
            return "No employees assigned."

        self.log(f"{self.name} (Manager): I’ll need help from {', '.join(roles)} for this task.")

        results = []
        threads = []

        def run_employee(emp: Employee, subtask: str):
            # Manager assigning task
            self.log(f"{self.name} (Manager): {emp.name}, this is aligned with your {emp.specialty} expertise. Please take it up.")

            # Employee acknowledges
            self.log(f"{emp.name} ({emp.specialty}): Sure {self.name}, I’ll handle it and update you once done.")

            r = emp.handle_task(subtask, context={"task": task})
            with self._lock:
                results.append(r)

            # Employee reports completion
            self.log(f"{emp.name} ({emp.specialty}): Hi {self.name}, I’ve completed my part and submitting it now.")

        # start threads for chosen employees
        for role in roles:
            emp = self.get_employee(role)
            if emp:
                t = threading.Thread(target=run_employee, args=(emp, task))
                t.start()
                threads.append(t)
            else:
                self.log(f"{self.name} (Manager): Oh, looks like no employee is available for {role} role.")

        # wait for all to complete
        for t in threads:
            t.join()

        # save to history
        record = {"task": task, "roles": roles, "results": results, "timestamp": time.time()}
        self.history.append(record)

        # Manager thanks employees
        self.log(f"{self.name} (Manager): Thanks team, appreciate the quick turnaround!")

        # aggregate results
        aggregated = self.aggregate_results(results)
        self.log(f"{self.name} (Manager): Sharing the final results with the requester.")
        return aggregated

    def aggregate_results(self, results: list) -> str:
        """
        Aggregate each employee's result under a header.
        """
        blocks = []
        for r in results:
            blocks.append(f"=== {r['employee']} ({r['specialty']}) ===\n{r['result']}\n")
        return "\n".join(blocks)
