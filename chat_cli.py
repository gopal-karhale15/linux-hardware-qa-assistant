
from gemini_assistant import HardwareAssistant


def main():
    print("\n====================================")
    print("     LINUX HARDWARE Q&A ASSISTANT")
    print("====================================")
    print("Ask questions about your computer.")
    print("Commands: /exit to quit | /reset to reset chat")
    print("------------------------------------")

    assistant = HardwareAssistant()

    while True:
        try:
            question = input("\nYou: ").strip()

            if not question:
                continue

            if question.lower() in ["/exit", "exit", "quit"]:
                print("\nAssistant: Goodbye!")
                break

            if question.lower() == "/reset":
                assistant = HardwareAssistant()
                print("Assistant: Conversation reset.")
                continue

            print("\nAssistant: Thinking...")

            answer = assistant.ask(question)
            print(f"\nAssistant: {answer}")

        except KeyboardInterrupt:
            print("\n\nAssistant: Goodbye!")
            break

        except Exception as error:
            print(f"\nError: {error}")
            print("Please try again.")


if __name__ == "__main__":
    main()
