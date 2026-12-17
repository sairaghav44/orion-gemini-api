# ORION

A Python application that connects to Google's Gemini API. It supports a command-line interface and a REST API built with FastAPI.

## Features

- Send prompts to Gemini and receive text responses.
- Optional system instructions and temperature settings.
- Command-line chat mode.
- FastAPI endpoints for health checks and prompt requests.
- API key loaded from environment variables.

## Requirements

- Python 3.10 or later
- A Google Gemini API key

## Setup

Clone the repository and install the dependencies:

```bash
git clone https://github.com/sairaghav44/orion-gemini-api.git
cd orion-gemini-api
pip install fastapi uvicorn python-dotenv google-genai pydantic
```

Create a `.env` file in the project directory:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.8-flash
```

Keep the `.env` file private. Do not commit API keys to GitHub.

## Usage

Start the command-line chat:

```bash
python orion.py
```

Send a single prompt:

```bash
python orion.py "Explain how HTTP APIs work"
```

Start the API server:

```bash
python orion.py serve
```

The server runs locally at `http://127.0.0.1:8000`.

## API Endpoints

### `GET /`

Returns the application status and configured model.

### `POST /ask`

Request body:

```json
{
  "prompt": "Explain how HTTP APIs work",
  "system_instruction": "Keep the explanation concise",
  "temperature": 0.7
}
```

The response includes the model name, original prompt, and generated text.

Interactive API documentation is available at `http://127.0.0.1:8000/docs` while the server is running.
