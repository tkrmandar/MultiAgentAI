# app.py - 
from worker import Employee
from delegate import Manager

if __name__ == "__main__":
    backend_emp = Employee("Mandar", "backend", model="llama2")
    frontend_emp = Employee("Viraj", "frontend", model="llama2")
    qa_emp = Employee("Bhagyashri", "qa", model="llama2")

    mgr = Manager([backend_emp, frontend_emp, qa_emp], model="llama2")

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



# from delegate import Manager
# from worker import Employee

# math_emp = Employee("Alice", "math")
# text_emp = Employee("Bob", "text")

# manager = Manager([math_emp, text_emp])

# while True:
#     user_input = input("Enter a task (or type 'exit'): ")
#     if user_input.lower() == "exit":
#         break

#     result = manager.assign_task(user_input)
#     print(f"[RESULT] {result}\n")