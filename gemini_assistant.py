
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

from hardware import (
    get_cpu_info,
    get_ram_info,
    get_storage_info,
    get_gpu_info,
    get_all_hardware,
)


# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )


# Gemini configuration
client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


# System instructions
SYSTEM_INSTRUCTION = """
You are a Linux Hardware Q&A Assistant.

Your job is to answer questions about the user's computer
using the provided hardware tools.

ACCURACY RULES:

1. Never invent hardware specifications.
2. Use hardware tools whenever actual system information
   is required.
3. Clearly identify information unavailable in WSL2.
4. RAM reported by free -h is memory visible to the WSL2
   environment, NOT necessarily the laptop's physical RAM.
5. Never convert WSL2-visible RAM into a claim about the
   host computer's installed RAM.
6. Explain that available RAM is not the same as
   completely free RAM.
7. Never describe WSL virtual disks as confirmed
   physical SSDs or HDDs.
8. Do not guess the purpose of a storage device.
9. Microsoft Basic Render Driver is a detected virtual
   or software graphics adapter in this environment.
10. Do not claim that the detected virtual adapter
    identifies the physical GPU.
11. Clearly distinguish detected information from
    unavailable information.

CONVERSATION RULES:

12. Answer follow-up questions using conversation history.
13. Compare hardware using actual collected information.
14. Explain technical information in simple language.
15. If information is unavailable, say so honestly.

SECURITY RULES:

16. Never execute arbitrary shell commands.
17. Never request commands from the user to execute.
18. Use only the provided hardware tools.
19. Never modify system settings or files.
20. Hardware tools are read-only.
"""


# Function declarations for Gemini
TOOLS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_cpu_info",
                description=(
                    "Get CPU model, physical core count "
                    "and thread count."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {},
                },
            ),
            types.FunctionDeclaration(
                name="get_ram_info",
                description=(
                    "Get RAM and memory information "
                    "visible to the Linux environment."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {},
                },
            ),
            types.FunctionDeclaration(
                name="get_storage_info",
                description=(
                    "Get detected storage devices and "
                    "their sizes."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {},
                },
            ),
            types.FunctionDeclaration(
                name="get_gpu_info",
                description=(
                    "Get detected graphics controller "
                    "information."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {},
                },
            ),
            types.FunctionDeclaration(
                name="get_all_hardware",
                description=(
                    "Get a complete hardware report "
                    "including CPU, RAM, storage and GPU."
                ),
                parameters_json_schema={
                    "type": "object",
                    "properties": {},
                },
            ),
        ]
    )
]


# Fixed allow-list of approved Python functions
ALLOWED_FUNCTIONS = {
    "get_cpu_info": get_cpu_info,
    "get_ram_info": get_ram_info,
    "get_storage_info": get_storage_info,
    "get_gpu_info": get_gpu_info,
    "get_all_hardware": get_all_hardware,
}


class HardwareAssistant:

    def __init__(self):
        self.history = []

    def ask(self, question):

        if not isinstance(question, str) or not question.strip():
            return "Please enter a valid question."

        # Add user question to conversation history
        self.history.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=question)
                ],
            )
        )

        # Limit function-calling iterations
        for _ in range(4):

            # Retry temporary Gemini server errors
            response = None

            for attempt in range(3):
                try:
                    response = client.models.generate_content(
                        model=MODEL,
                        contents=self.history,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            tools=TOOLS,
                            temperature=0.2,
                        ),
                    )
                    break

                except errors.ServerError:
                    if attempt == 2:
                        raise

                    wait_time = 2 ** (attempt + 1)

                    print(
                        f"\nGemini server is busy. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

            if response is None or not response.candidates:
                return "Gemini did not return a response."

            model_content = response.candidates[0].content

            self.history.append(model_content)

            function_calls = response.function_calls

            # If Gemini returns a normal text response
            if not function_calls:
                return (
                    response.text
                    or "I could not generate an answer."
                )

            function_response_parts = []

            # Execute only approved functions
            for call in function_calls:

                function = ALLOWED_FUNCTIONS.get(call.name)

                if function is None:
                    result = {
                        "error": "Function not allowed."
                    }

                else:
                    try:
                        # Hardware functions accept no arguments
                        result = function()

                    except Exception as error:
                        result = {
                            "error": (
                                "Hardware tool failed: "
                                + str(error)
                            )
                        }

                # Return tool result to Gemini
                function_response_parts.append(
                    types.Part.from_function_response(
                        name=call.name,
                        response={
                            "result": result
                        },
                    )
                )

            # Gemini supports user/model roles
            self.history.append(
                types.Content(
                    role="user",
                    parts=function_response_parts,
                )
            )

        return (
            "Maximum tool-call limit reached. "
            "Please ask a simpler question."
        )
