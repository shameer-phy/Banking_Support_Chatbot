"""Connect to OpenAI and fine-tune a model using the prepared JSONL data.

This script is written for the OpenAI Python client v2.14.0 which uses the
OpenAI client class (from openai import OpenAI). The script uploads a JSONL
training file, starts a fine-tune job, and polls until completion to return
the fine-tuned model ID.
"""
from openai import OpenAI
import os
import time
import sys

# Initialize client. OpenAI() will pick up OPENAI_API_KEY from environment if present.
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def fine_tune_model(training_file: str, model: str = "gpt-4o-mini-2024-07-18", n_epochs: int = 4) -> str:
    """Upload training file and create a fine-tune job.

    Returns the fine-tune job ID.
    """
    if not os.path.isfile(training_file):
        raise FileNotFoundError(f"Training file not found: {training_file}")

    # Upload the training file
    with open(training_file, "rb") as f:
        resp = client.files.create(file=f, purpose="fine-tune")

    # resp may be a model object or dict depending on client; handle both.
    training_file_id = getattr(resp, "id", None) or resp.get("id")
    print(f"Uploaded training file with ID: {training_file_id}")

    # Create fine-tuning job
    ft = client.fine_tuning.jobs.create(training_file=training_file_id, model=model)
    fine_tune_id = getattr(ft, "id", None) or ft.get("id")
    print("Fine-tuning started. Fine-tune ID:", fine_tune_id)
    return fine_tune_id


def monitor_fine_tuning(fine_tune_id: str, poll_interval: int = 15) -> str | None:
    """Poll the fine-tune job until it completes. Returns the fine-tuned model ID on success.

    If the job fails, returns None.
    """
    while True:
        status_resp = client.fine_tuning.jobs.retrieve(fine_tune_id)
        status = getattr(status_resp, "status", None) or status_resp.get("status")
        print(f"Fine-tune status: {status}")
        if status in ("succeeded", "failed"):
            break
        time.sleep(poll_interval)

    if status == "succeeded":
        fine_tuned_model = getattr(status_resp, "fine_tuned_model", None) or status_resp.get("fine_tuned_model")
        print(f"Fine-tuning succeeded. Fine-tuned model ID: {fine_tuned_model}")
        return fine_tuned_model
    else:
        print("Fine-tuning failed. See status details:", status_resp)
        return None


if __name__ == "__main__":
    # Locate training file relative to this script (project/data/training_data.jsonl)
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    training_file = os.path.join(data_dir, "training_data.jsonl")

    try:
        fine_tune_id = fine_tune_model(training_file)
        print(f"Fine-tune job created with ID: {fine_tune_id}")
        fine_tuned_model_id = monitor_fine_tuning(fine_tune_id)
        print(f"Fine-tuned model ID: {fine_tuned_model_id}")
        #write the fine-tuned model ID to a file for later use
        if fine_tuned_model_id:
            model_id_file = os.path.join(data_dir, "fine_tuned_model_id.txt")
            with open(model_id_file, "w") as mf:
                mf.write(fine_tuned_model_id)
            print(f"Fine-tuned model ID written to {model_id_file}")
    except Exception as e:
        print("Error during fine-tune flow:", e)
        sys.exit(1)
