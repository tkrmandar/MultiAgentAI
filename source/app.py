from worker import Employee
from delegate import Manager

if __name__ == "__main__":
    backend_emp = Employee("Mandar", "backend", model="llama2")
    frontend_emp = Employee("Viraj", "frontend", model="llama2")
    qa_emp = Employee("Bhagyashri", "qa", model="llama2")

    mgr = Manager([backend_emp, frontend_emp, qa_emp], model="llama2", name="Subodh")

    print("Simple multi-agent simulation. Type 'exit' to quit.")
    while True:
        task = input("\nEnter a task (or type 'exit'): ").strip()
        if not task:
            continue
        if task.lower() == "exit":
            print("Shutting down.")
            break

        result = mgr.assign_task(task)
        print("\n[RESULT]\n")
        print(result)
