# Linux Hardware Q&A Assistant

An AI-powered command-line assistant that answers natural-language questions about Linux laptop hardware using Python system utilities and Google's Gemini API.

## Features

- CPU model, physical cores and threads detection.
- RAM total, used and available memory detection.
- Storage device and mount-point information.
- GPU information detection.
- Complete hardware report.
- Natural-language question answering using Gemini.
- Follow-up questions with conversation history.
- Safe, predefined hardware function calling.
- Error handling and command timeout protection.

## Technology Stack

- Python
- Google Gemini API
- Google GenAI SDK
- python-dotenv
- Linux system utilities

## Project Structure

```text
linux-hardware-qa-assistant/
├── .gitignore
├── .env.example
├── README.md
├── requirements.txt
├── hardware.py
├── gemini_assistant.py
├── chat_cli.py
└── main.py
## Requirements

- Linux environment or WSL2 with Ubuntu.
- Python 3.
- Google Gemini API key.
- Linux utilities: lscpu, free, lsblk and lspci.

## Installation

### 1. Clone the repository

    git clone https://github.com/gopal-karhale15/linux-hardware-qa-assistant.git
    cd linux-hardware-qa-assistant

### 2. Install Linux utilities

    sudo apt update
    sudo apt install -y util-linux pciutils

### 3. Create and activate virtual environment

    python3 -m venv .venv
    source .venv/bin/activate

### 4. Install dependencies

    pip install -r requirements.txt

### 5. Configure Gemini API key

Create a `.env` file:

    GEMINI_API_KEY=your_gemini_api_key

Never upload your actual API key to GitHub.

### 6. Run the assistant

    python chat_cli.py

## Example Questions

- What is my CPU model?
- How many CPU cores and threads do I have?
- How much RAM is available?
- Which GPU is detected?
- Show me my complete hardware report.
- Compare my CPU and RAM.

## Tool Calling Architecture

1. User enters a question through the CLI.
2. Gemini interprets the question.
3. Gemini selects an available predefined hardware function.
4. Python executes that function.
5. Hardware information is returned to Gemini.
6. Gemini generates a natural-language answer.

## Security

- Only predefined hardware functions are available.
- Arbitrary LLM-generated shell commands are not executed.
- Subprocess calls use argument lists instead of `shell=True`.
- Command execution has a timeout.
- API credentials are stored in environment variables.
- `.env` and virtual-environment files are excluded from Git.
- `.env.example` provides a placeholder for API configuration without exposing credentials.

## WSL2 Compatibility and Limitations

When running inside WSL2, some hardware information belongs to the virtualized Linux environment rather than the physical laptop.

- RAM values represent memory available to WSL2.
- Storage devices may be virtual disks.
- GPU information may show a virtual or software adapter.
- SMBIOS/DMI information may not be available.

The assistant should explain these limitations instead of presenting virtualized information as confirmed physical hardware specifications.

## Testing

The project has been tested for:

- CPU, RAM, storage and GPU detection.
- Complete hardware report generation.
- Follow-up questions and conversation history.
- Invalid command rejection.
- Prompt-injection safety.
- Gemini API integration.

## Author

Developed as part of the NxtWave technical assignment.
