# BankingCustomerSupport_Chatbot

Small project that prepares FAQ/training data and fine-tunes an OpenAI model to serve as a customer-support chatbot for banking-related queries.

This repository includes scripts for preparing training data and creating a fine-tune job using the OpenAI Python client v2.14.0.

## Contents

- `data/` - dataset files used by the scripts:
	- `faq.csv`, `transcripts.csv` — source data (examples)
	- `training_data.jsonl` — fine-tune JSONL expected by OpenAI
	- `fine_tuned_model_id.txt` — (optional) contains the fine-tuned model ID used by `scripts/chatbot.py`
- `scripts/`
	- `prepare_jsonl.py` — convert CSV/FAQ into the OpenAI JSONL format
	- `finetune.py` — uploads the JSONL, starts a fine-tune job, and polls for completion (written for `openai==2.14.0`)
	- `chatbot.py` — Streamlit chat UI that uses the fine-tuned model ID from `data/fine_tuned_model_id.txt`
- `requirements.txt` - Python dependencies

## Prerequisites

- Python 3.11+ (the scripts use modern typing syntax)
- An OpenAI API key with permission to create files and fine-tune jobs

Install the pinned OpenAI client and other requirements:

```powershell
pip install -r requirements.txt
# or pin/ensure the OpenAI client version used here
pip install "openai==2.14.0"
```

If you prefer to pin in `requirements.txt`, add `openai==2.14.0` there.

## Setup

1. Place or prepare your source data in `data/`.
2. Run the CSV-to-JSONL converter to produce `data/training_data.jsonl`:

```powershell
python .\scripts\prepare_jsonl.py --input data\faq.csv --output data\training_data.jsonl
```

Adjust the command as needed for `transcripts.csv` or other sources.

## Fine-tuning

The included `scripts/finetune.py` is written to use the OpenAI Python client v2.14.0 and the `OpenAI` client class. By default it looks for `data/training_data.jsonl` relative to the project.

Basic usage (PowerShell example):

```powershell
#$env:OPENAI_API_KEY = 'sk-...'
$env:OPENAI_API_KEY = 'sk-...your key...'
python .\scripts\finetune.py --model gpt-4o-mini-2024-07-18 --n-epochs 4 --poll-interval 15
```

Notes:
- Not all OpenAI models support fine-tuning. If you see an error like:

	`Model gpt-4o-mini is not available for fine-tuning or does not exist (model_not_available)`

	then pick a supported base model or contact your account admin. The `finetune.py` script attempts to surface this error and list available models.

- If you receive authentication/permission errors, confirm the `OPENAI_API_KEY` is set and has required permissions.

## Running the Chat UI (Streamlit)

The project includes a Streamlit-based chat UI at `scripts/chatbot.py`. Launch it with Streamlit so the UI has the proper runtime context.

PowerShell example:

```powershell
# set your key for the session and run the app
$env:OPENAI_API_KEY = 'sk-...your key...'
streamlit run .\scripts\chatbot.py
```

Notes about the UI:
- The app reads the fine-tuned model ID from `data/fine_tuned_model_id.txt`. Make sure that file exists and contains the model ID produced by the fine-tune job.
- The UI uses Streamlit's chat components (`st.chat_message` / `st.chat_input`) if available for a mobile-like chat experience; older Streamlit versions will use a simple fallback.
- If you see repeated warnings like `missing ScriptRunContext`, run the app with `streamlit run` instead of `python`.

Troubleshooting the chat UI:
- If the assistant response appears as a raw object rather than text, the code attempts to extract the assistant message; if you still see raw output, please open an issue or paste one sample raw response object so the extraction can be improved.
- If the UI shows an error that `fine_tuned_model_id.txt` is missing, run the `finetune.py` script and use the `monitor_fine_tuning` output to get the fine-tuned model ID and save it to `data/fine_tuned_model_id.txt`.

## Quick run checklist
- Python 3.11+ installed
- `pip install -r requirements.txt` (or at least `openai==2.14.0` and `streamlit`)
- `data/training_data.jsonl` present for fine-tuning or `data/fine_tuned_model_id.txt` present for the chat UI
- Set `OPENAI_API_KEY` in your environment before running the scripts

## Troubleshooting

- Model not available: run the script with a different `--model` value. You can list available models from the API (the script provides a helper when the model fails) or use the OpenAI dashboard to check your account's available models.

- File not found: ensure `data/training_data.jsonl` exists and is valid JSONL (one JSON object per line).

- Version mismatch: if you get unexpected client errors, ensure you're using `openai==2.14.0`.

## Development & Testing

- Linting / type checks: run your preferred tools (ruff, mypy). The repo uses Python 3.11+ features.

- You can run `finetune.py` locally but be aware fine-tune jobs consume real credits and may take time.

## Next steps / Tips

- Add a small wrapper that uploads the training file and exits if you only want to test upload behavior.
- Add unit tests for the `prepare_jsonl.py` transformations to ensure training examples are well-formed.

## License

This project does not include a license by default. Add a `LICENSE` file if you want to make the project open source.

