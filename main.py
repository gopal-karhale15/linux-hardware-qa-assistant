import json
from hardware import get_all_hardware


def show_hardware():
    data = get_all_hardware()

    print("\n========== SYSTEM HARDWARE ==========")
    print(json.dumps(data, indent=4))
    print("=====================================\n")


def chatbot():
    print("\n=== HARDWARE Q&A ASSISTANT ===")
    print("Ask about CPU, RAM, storage or GPU.")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ").strip().lower()

        if question in ["exit", "quit", "bye"]:
            print("Assistant: Goodbye!")
            break

        elif "hardware" in question or "system details" in question:
            show_hardware()

        elif "cpu" in question or "processor" in question:
            print("Assistant:", get_all_hardware()["cpu"])

        elif "ram" in question or "memory" in question:
            print("Assistant:", get_all_hardware()["ram"])

        elif "storage" in question or "disk" in question or "ssd" in question:
            print("Assistant:", get_all_hardware()["storage"])

        elif "gpu" in question or "graphics" in question:
            print("Assistant:", get_all_hardware()["gpu"])

        else:
            print("Assistant: I can answer questions about CPU, RAM, storage and GPU.")


if __name__ == "__main__":
    chatbot()
