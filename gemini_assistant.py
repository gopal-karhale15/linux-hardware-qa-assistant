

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

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing. Check your .env file.")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"

SYSTEM_INSTRUCTION = """
You are a Linux Hardware Q&A Assistant.

Use the available hardware tools to answer questions accurately.

ACCURACY:
- Never invent hardware specifications.
- Use the most relevant hardware tool for each question.
- Prefer one tool call when one is sufficient.
- Use get_all_hardware only when a complete report is requested.
- RAM values describe memory visible to Linux/WSL2, not necessarily
  the physical host laptop RAM.
- Never describe WSL virtual disks as confirmed physical SSDs.
- Do not guess unavailable GPU or hardware information.
- Clearly explain unavailable information.
- Explain technical information in simple language.

CONVERSATION:
- Remember previous questions and answers.
- Answer follow-up questions using conversation history.
- Keep answers concise and accurate.

SECURITY:
- Never execute arbitrary shell commands.
- Never request commands from the user.
- Use only the provided hardware tools.
- Hardware tools are read-only.
- Never modify system settings or files.
"""

TOOLS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_cpu_info",
                description="Get CPU model, architecture, physical cores and threads.",
                parameters_json_schema={"type": "object", "properties": {}},
            ),
            types.FunctionDeclaration(
                name="get_ram_info",
                description="Get RAM information visible to Linux, including available memory.",
                parameters_json_schema={"type": "object", "properties": {}},
            ),
            types.FunctionDeclaration(
                name="get_storage_info",
                description="Get detected Linux storage devices and their sizes.",
                parameters_json_schema={"type": "object", "properties": {}},
            ),
            types.FunctionDeclaration(
                name="get_gpu_info",
                description="Get detected graphics controller information.",
                parameters_json_schema={"type": "object", "properties": {}},
            ),
            types.FunctionDeclaration(
                name="get_all_hardware",
                description="Get a complete CPU, RAM, storage and GPU report.",
                parameters_json_schema={"type": "object", "properties": {}},
            ),
        ]
    )
]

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

        self.history.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=question)],
            )
        )

        # Maximum two tool-calling rounds
        for _ in range(2):

            response = None

            # One retry for temporary server errors
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=MODEL,
                        contents=self.history,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            tools=TOOLS,
                            temperature=0.1,
                            max_output_tokens=512,
                        ),
                    )
                    break

                except errors.ServerError:
                    if attempt == 1:
                        raise

                    print("\nGemini server is busy. Retrying once...")
                    time.sleep(1)

            if response is None or not response.candidates:
                return "Gemini did not return a response. Please try again."

            model_content = response.candidates[0].content
            self.history.append(model_content)

            function_calls = response.function_calls

            if not function_calls:
                return response.text or "I could not generate an answer."

            function_response_parts = []

            for call in function_calls:

                function = ALLOWED_FUNCTIONS.get(call.name)

                if function is None:
                    result = {"error": "Function not allowed."}
                else:
                    try:
                        result = function()
                    except Exception as error:
                        result = {
                            "error": "Hardware tool failed: " + str(error)
                        }

                function_response_parts.append(
                    types.Part.from_function_response(
                        name=call.name,
                        response={"result": result},
                    )
                )

            self.history.append(
                types.Content(
                    role="user",
                    parts=function_response_parts,
                )
            )

        return "Tool-call limit reached. Please try a simpler question."
