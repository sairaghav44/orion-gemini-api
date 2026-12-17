
import os
import sys

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
from google.genai import errors
from pydantic import BaseModel, Field


# ============================================================
# 1. CONFIGURATION
# ============================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

_client = None


def get_client() -> genai.Client:
    global _client

    # Initialize the Gemini client only when needed and reuse it.
    if _client is None:
        if not API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set. Check your .env file.")

        _client = genai.Client(api_key=API_KEY)

    return _client


# ============================================================
# 2. CORE LOGIC: GEMINI API
# ============================================================

def ask_gemini(
    prompt: str,
    system_instruction: str | None = None,
    temperature: float | None = None,
) -> str:

    client = get_client()

    # Build the request using the required model and user prompt.
    request = {
        "model": MODEL_NAME,
        "input": prompt,
    }

    # Add optional configuration only when supplied.
    if system_instruction is not None:
        request["system_instruction"] = system_instruction

    if temperature is not None:
        request["generation_config"] = {"temperature": temperature}

    # Send the request through Gemini's Interactions API.
    interaction = client.interactions.create(**request)

    # Extract generated text, providing a fallback for empty responses.
    return interaction.output_text or "(Gemini returned no text.)"


# ============================================================
# 3. FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="ORION",
    description="An AI-powered API using Google's Gemini Interactions API.",
    
    version="0.2.0",
)


class AskRequest(BaseModel):
    # Define the incoming data and validate its values.
    prompt: str = Field(..., min_length=1)
    system_instruction: str | None = None
    temperature: float | None = Field(default=2.0, ge=0.0, le=2.0)


class AskResponse(BaseModel):
    # Define the structure of the response returned to the client.
    model: str
    prompt: str
    response: str


@app.get("/")
def health_check():

    # Return basic application information without contacting Gemini.
    return {
        "app": "ORION",
        "status": "running",
        "model": MODEL_NAME,
    }


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest):

    try:
        # Pass validated request data to the shared Gemini function.
        text = ask_gemini(
            prompt=body.prompt,
            system_instruction=body.system_instruction,
            temperature=body.temperature,
        )

    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    except errors.APIError as exc:
        code = getattr(exc, "code", None)

        # Convert Gemini API errors into appropriate HTTP status codes.
        if code == 429:
            status = 429
        elif code in (400, 401, 403):
            status = 401 if code in (401, 403) else 400
        else:
            status = 502

        raise HTTPException(
            status_code=status,
            detail=f"Gemini API error: {exc}",
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Could not reach Gemini: {exc}",
        )

    # Return the generated response using the defined response model.
    return AskResponse(
        model=MODEL_NAME,
        prompt=body.prompt,
        response=text,
    )


# ============================================================
# 4. COMMAND LINE INTERFACE
# ============================================================

def run_cli_once(prompt: str) -> None:

    try:
        print(ask_gemini(prompt))

    except RuntimeError as exc:
        print(f"Setup problem: {exc}")

    except errors.APIError as exc:
        print(f"Gemini API error (code {getattr(exc, 'code', '?')}): {exc}")

    except Exception as exc:
        print(f"Something went wrong: {exc}")


def run_cli_chat() -> None:

    print(f"ORION ready (model: {MODEL_NAME}). Type 'quit' to exit.\n")

    while True:
        try:
            # Capture the user's message and remove unnecessary whitespace.
            prompt = input("You: ").strip()

        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if prompt.lower() in ("quit", "exit"):
            print("Bye!")
            break

        if not prompt:
            continue

        print("ORION: ", end="")

        # Reuse the single-prompt function for each conversation turn.
        run_cli_once(prompt)
        print()


# ============================================================
# 5. SERVER
# ============================================================

def run_server() -> None:

    import uvicorn

    # Start the FastAPI application on the local machine.
    uvicorn.run(app, host="127.0.0.1", port=8000)


# ============================================================
# 6. MAIN ENTRY POINT
# ============================================================

def main() -> None:

    args = sys.argv[1:]

    # Select the execution mode based on supplied command-line arguments.
    if not args:
        run_cli_chat()

    elif args[0] == "serve":
        run_server()

    else:
        run_cli_once(" ".join(args))


# Execute main() only when this file is launched directly.
if __name__ == "__main__":
    main()