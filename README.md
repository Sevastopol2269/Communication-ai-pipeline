<div align="center">
  <img src="assets/ai-cup-logo.png" alt="AI Cup project logo" width="160">
  <h1>M&amp;A Communication Intelligence Pipeline</h1>
  <p>Turn unstructured business emails and meeting transcripts into structured pipeline insights.</p>
</div>

## Overview

This project explores automating the review of M&A-related communications. It processes email text and meeting transcripts, uses a combination of rule-based extraction and a locally hosted language model, and writes the resulting information to Excel workbooks.

The repository currently contains two separate workflows:

- **Email workflow:** extracts company and contact details, interaction dates, summaries, and next steps. It can use a local text file as input; an optional Gmail utility retrieves an email.
- **Transcript workflow:** processes `.txt` transcripts and `.docx` documents to produce company names, meeting dates, summaries, decisions, and action items.

The project is a local prototype. Outputs should be reviewed before they are used for business decisions.

## How it works

```text
Email text ──┐
             ├─> Clean and prepare text ─> Rules + local LLM ─> Structured Excel output
Transcripts ─┘
```

The email and transcript workflows are launched independently. Both call the local LLM service configured in `src/extract/local_llm.py`.

## Example outputs

The following workbook screenshots show example records and output layouts from the project presentation.

### Email pipeline

![Example email pipeline workbook output](assets/email-pipeline-output.png)

### Meeting transcript workflow

<p align="center">
  <img src="assets/transcript-output-summary.png" alt="Transcript workbook showing extracted company, meeting date, and summary" width="49%">
  <img src="assets/transcript-output-actions.png" alt="Transcript workbook showing extracted decisions and action items" width="49%">
</p>

### Development workflow

![VS Code view of the project workspace and email ingestion script](assets/vscode-example.png)

## Features

- Extracts company names, contacts, dates, summaries, and follow-up information from email content.
- Aggregates email interactions by company in a second worksheet.
- Extracts meeting summaries, decisions, and action items from transcripts.
- Supports `.txt` transcripts and converts `.docx` transcripts to text.
- Combines deterministic date and entity rules with local LLM analysis.
- Stores workflow results in Excel files for review and reporting.

## Requirements

- Windows
- Python 3.10
- A locally running [llama.cpp](https://github.com/ggml-org/llama.cpp) server and a compatible GGUF model
- Gmail API OAuth credentials only if using the optional Gmail utility

The Python dependencies, including the spaCy English model, are listed in `requirements.txt`. Model weights, compiled llama.cpp binaries, credentials, and local input/output data are not included in this repository.

### Model and runtime used

- **Model:** Mistral-7B-Instruct-v0.2, GGUF `Q4_K_M` quantization. The local model metadata identifies it as `mistralai_mistral-7b-instruct-v0.2`; the local file was named `mistral-7b-instruct.Q4_K_M.gguf` and is about 4.37 GB.
- **Download:** A matching GGUF is available as [`mistral-7b-instruct-v0.2.Q4_K_M.gguf`](https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/blob/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf). Download only that file, not the whole model repository. The model weights are excluded from Git because of their size.
- **Runtime:** The local Windows build used llama.cpp build `7710`, commit [`2bbe4c2cf`](https://github.com/ggml-org/llama.cpp/commit/2bbe4c2cf).

To recreate the llama.cpp runtime at the recorded commit, build it from source:

```powershell
git clone https://github.com/ggml-org/llama.cpp.git
Set-Location llama.cpp
git checkout 2bbe4c2cf
cmake -B build
cmake --build build --config Release
```

Use the resulting `llama-server` executable with the downloaded GGUF model. The project calls the local server's `/completion` endpoint; the application does not select or download a model itself.

## Setup

From the project directory, create and activate a virtual environment, then install the dependencies:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start the llama.cpp server with a compatible GGUF model, listening on the local endpoint expected by the application:

```powershell
llama-server -m "C:\path\to\your-model.gguf" --host 127.0.0.1 --port 8080
```

The application sends completion requests to `http://127.0.0.1:8080/completion`. Keep the server running while processing emails or transcripts.

## Run the workflows

Run commands from the project directory.

### Email workflow

1. Provide the email content in `data/raw/mail_content.txt`.
2. Check and update `RAW_FILE_PATH` in `main3.py` to point to that file on your machine.
3. With the local LLM server running, execute:

   ```powershell
   python main3.py
   ```

The workflow writes and updates `data/output/output.xlsx`. It also creates or refreshes an `Output2` worksheet containing company-level interaction summaries and follow-up dates.

#### Optional Gmail input

`gmail_to_text.py` uses Gmail OAuth to retrieve the latest matching message and save its content as the email workflow input. To use it:

1. Enable the Gmail API for a Google Cloud project and create OAuth client credentials for a desktop application.
2. Place the credentials file at the project root as `client_secret.json`. The file is intentionally excluded from Git.
3. Configure at least one sender or subject filter in `gmail_to_text.py`, and update its `OUTPUT_PATH` for your local project location. The utility stops if both filters are unset.
4. Run `python gmail_to_text.py`, complete the OAuth flow, then run `python main3.py`.

The Gmail utility requests permission to modify messages and marks the retrieved message as read. Review the query and filters before running it against a real mailbox.

### Transcript workflow

1. Place `.txt` or `.docx` transcripts in `data/transcripts/`.
2. With the local LLM server running, execute:

   ```powershell
   python transcript_main.py
   ```

Results are appended to `data/output/transcript_output.xlsx`. A `.docx` transcript is converted to a neighboring `.txt` file during processing.

## Project structure

```text
.
├── assets/                 # README logo and presentation screenshots
├── data/
│   ├── raw/                # Local email input
│   ├── transcripts/        # Local transcript input
│   └── output/             # Generated workbooks
├── src/
│   ├── extract/            # Rule-based and LLM extraction
│   ├── ingest/             # File loading and Gmail authentication
│   ├── output/             # Email workbook creation
│   ├── preprocess/         # Text cleanup
│   └── transcript/         # Transcript processing and workbook output
├── gmail_to_text.py        # Optional Gmail input utility
├── main3.py                # Email workflow entry point
├── transcript_main.py      # Transcript workflow entry point
└── requirements.txt
```

## Data and privacy

Email and transcript content, OAuth credentials, tokens, generated workbooks, and local model files may contain sensitive information. Keep them out of source control. The repository's `.gitignore` excludes the project data, generated Excel files, credential files, tokens, and model binaries; check `git status` before publishing.

The LLM request is sent to the configured local llama.cpp server. The optional Gmail utility still accesses Gmail through Google's API, so its OAuth permissions and mailbox filters should be reviewed separately.

## Current limitations

- The email entry point and Gmail utility contain machine-specific input/output paths that must be updated for a different installation.
- The Gmail utility processes one matching email per run.
- A locally running LLM server and separately obtained model are required for both workflows.
- Extraction is model- and input-dependent; validate summaries, dates, company names, and action items before relying on them.
