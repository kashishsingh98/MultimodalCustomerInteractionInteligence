# Multimodal Customer Interaction Intelligence

A production-style Generative AI pipeline that transforms customer call recordings and business documents into validated, analysis-ready data.

The project demonstrates how multimodal inputs can be processed through reusable AI components instead of isolated scripts. It analyzes customer-support audio, extracts invoice data from documents, validates model responses with Pydantic, and exports the results to CSV for reporting or downstream analytics.

## What it does

The application runs two workflows:

1. **Customer call intelligence**
   - Processes WAV call recordings
   - Identifies the customer and issue category
   - Produces a concise conversation summary
   - Extracts the resolution and customer sentiment

2. **Document intelligence**
   - Processes invoices and supported business documents
   - Extracts the invoice number, date, vendor, and total amount
   - Validates the extracted fields before export

Both workflows share centralized model access, retry handling, rate limiting, logging, and API cost tracking.

## Key capabilities

- Multimodal audio and document processing
- Structured output validation with Pydantic
- Batch discovery and processing of input files
- Exponential-backoff retries for transient OpenAI API failures
- Requests-per-minute rate limiting
- Token usage and estimated API cost tracking
- Centralized logging for troubleshooting
- Configurable prompts, models, limits, and paths
- CSV output suitable for analytics and reporting
- Modular processors and schemas that can be extended to new use cases

## Architecture

~~~mermaid
flowchart TD
    A[Audio recordings] --> B[Audio processor]
    C[Business documents] --> D[Document processor]
    B --> E[Centralized LLM manager]
    D --> E
    E --> F[Pydantic validation]
    E --> G[Retry and rate limiting]
    E --> H[Usage and cost tracking]
    F --> I[Structured CSV outputs]
    G --> J[Application logs]
~~~

## Processing flow

### Audio pipeline

    WAV customer call
          ↓
    Base64 audio encoding
          ↓
    OpenAI audio model
          ↓
    CustomerCallSummary validation
          ↓
    data/output/customer_call_analysis.csv

The generated record contains:

| Field | Description |
|---|---|
| customer_name | Customer name mentioned in the conversation |
| issue_category | Primary support issue |
| summary | Concise conversation summary |
| resolution | Resolution or next action |
| sentiment | Overall customer sentiment |

### Document pipeline

    Invoice or business document
          ↓
    OpenAI file upload
          ↓
    GPT-4.1 structured extraction
          ↓
    InvoiceDetails validation
          ↓
    data/output/customer_document_analysis.csv

The generated record contains:

| Field | Description |
|---|---|
| invoice_number | Invoice identifier |
| invoice_date | Invoice date |
| vendor_name | Vendor or company name |
| total_amount | Total invoice amount |

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| AI | OpenAI API, GPT-4.1, gpt-audio-1.5 |
| Validation | Pydantic |
| Data processing | Pandas |
| Document support | PyMuPDF, python-docx |
| Configuration | TOML, python-dotenv |
| Token accounting | tiktoken |
| Progress tracking | tqdm |

## Project structure

    .
    ├── data/
    │   ├── input/
    │   │   ├── audio/
    │   │   └── documents/
    │   └── output/
    ├── logs/
    ├── notebooks/
    ├── prompts/
    │   ├── audio_prompt.txt
    │   └── document_prompt.txt
    ├── src/
    │   ├── schemas/
    │   │   ├── audio_schema.py
    │   │   └── document_schema.py
    │   ├── audio_processor.py
    │   ├── config.py
    │   ├── cost_tracker.py
    │   ├── document_processor.py
    │   ├── llm_manager.py
    │   ├── logger.py
    │   ├── rate_limiter.py
    │   ├── retry_handler.py
    │   └── utils.py
    ├── config.toml
    ├── main.py
    ├── requirements.txt
    └── README.md

## Getting started

### Prerequisites

- Python 3.11 recommended
- An OpenAI API key
- At least one WAV file and one supported document to process

### 1. Clone the repository

    git clone https://github.com/kashishsingh98/MultimodalCustomerInteractionInteligence.git
    cd MultimodalCustomerInteractionInteligence

### 2. Create and activate a virtual environment

macOS or Linux:

    python3.11 -m venv .venv
    source .venv/bin/activate

Windows PowerShell:

    py -3.11 -m venv .venv
    .venv\Scripts\Activate.ps1

### 3. Install dependencies

    pip install -r requirements.txt

### 4. Configure the API key

Create a file named **.env** in the project root:

    OPENAI_API_KEY=your_openai_api_key

The file is excluded from Git and should never be committed.

### 5. Add input files

- Place WAV recordings in **data/input/audio/**
- Place invoices or supported documents in **data/input/documents/**

The current pipeline expects input in both directories.

### 6. Run the pipeline

    python main.py

Generated files are written to:

- **data/output/customer_call_analysis.csv**
- **data/output/customer_document_analysis.csv**

Runtime logs are written under **logs/**.

## Reliability and observability

The central LLM manager applies shared operational controls to model requests:

- Retries rate-limit, timeout, connection, and internal-server failures
- Uses configurable exponential backoff
- Enforces a configurable request-per-minute limit
- Records token usage and estimates API cost
- Logs processing activity and failures
- Tracks completed and failed files in the generated CSVs

These settings can be changed in **config.toml**.

## Example output

### Customer call analysis

| customer_name | issue_category | summary | resolution | sentiment |
|---|---|---|---|---|
| John Smith | Billing | Customer reported an incorrect charge | Refund initiated | Neutral |

### Invoice extraction

| invoice_number | invoice_date | vendor_name | total_amount |
|---|---|---|---|
| INV-2026-89412 | July 29, 2026 | Apex Global Logistics Inc. | $1,450.00 USD |

## Design highlights

- **Separation of concerns:** audio, documents, model access, configuration, reliability, and schemas are isolated into focused modules.
- **Schema-first extraction:** Pydantic models make AI responses predictable and easier to consume downstream.
- **Configuration-driven behavior:** model, retry, rate-limit, cost, logging, and path settings are externalized.
- **Extensible processing:** new modalities and schemas can be added without redesigning the entire pipeline.

## Roadmap

- REST API using FastAPI
- Database-backed processing history
- Docker packaging and cloud deployment
- Asynchronous batch processing
- Human-in-the-loop review
- Analytics dashboard
- Automated tests and CI
- Additional modalities such as images and email

## Security note

This project sends selected input files to the configured OpenAI API. Do not use sensitive customer data without appropriate authorization, redaction, retention controls, and organizational security review.

## License

This repository is currently provided as an educational and portfolio project. Add a dedicated license file before reusing it in another project or distributing modified versions.
