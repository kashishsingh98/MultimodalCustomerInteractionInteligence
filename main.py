
"""
main.py

Entry point for the Enterprise Customer Interaction Intelligence Platform.

Run:
    python main.py
"""

from pathlib import Path
import sys
import warnings

warnings.filterwarnings("ignore")

# ============================================================
# Project Paths
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

INPUT_AUDIO_DIR = PROJECT_ROOT / "data" / "input" / "audio"
INPUT_DOCUMENT_DIR = PROJECT_ROOT / "data" / "input" / "documents"
OUTPUT_DATA_DIR = PROJECT_ROOT / "data" / "output"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

# ============================================================
# Imports
# ============================================================

import pandas as pd
from tqdm.auto import tqdm

from src.audio_processor import audio_processor
from src.document_processor import document_processor
from src.schemas.audio_schema import CustomerCallSummary
from src.schemas.document_schema import InvoiceDetails
from src.cost_tracker import cost_tracker
from src import utils


# ============================================================
# Initialization
# ============================================================

def initialize():
    """Print the banner, prepare the output folder, and load prompts."""
    print("=" * 60)
    print("Enterprise Customer Interaction Intelligence Platform")
    print("=" * 60)

    OUTPUT_DATA_DIR.mkdir(parents=True, exist_ok=True)

    audio_prompt = utils.load_prompt(PROMPTS_DIR / "audio_prompt.txt")
    document_prompt = utils.load_prompt(PROMPTS_DIR / "document_prompt.txt")

    return audio_prompt, document_prompt


# ============================================================
# Shared Helper
# ============================================================

def print_summary(label, df):
    """Print a small Total/Successful/Failed report for any results dataframe."""
    completed = (df["status"] == "Completed").sum()
    print(f"\n{label} Pipeline Summary")
    print(f"Total {label} : {len(df)}")
    print(f"Successful : {completed}")
    print(f"Failed : {len(df) - completed}")


# ============================================================
# Audio Pipeline
# ============================================================

def process_audio_files(audio_prompt):
    """Transcribe/summarize every .wav file and save the results to CSV."""
    print("\nDiscovering audio files...")
    audio_df = utils.discover_files(INPUT_AUDIO_DIR, "*.wav")
    print(f"Found {len(audio_df)} audio file(s).")

    results = []

    for index, row in tqdm(audio_df.iterrows(), total=len(audio_df), desc="Processing Audio Files"):
        try:
            response = audio_processor.process_audio(
                file_path=row["file_path"],
                prompt=audio_prompt,
                response_schema=CustomerCallSummary,
            )
            results.append(response.model_dump())
            audio_df.loc[index, "status"] = "Completed"

        except Exception as e:
            audio_df.loc[index, "status"] = f"Failed: {e}"
            results.append(
                {"customer_name": None, "issue_category": None, "summary": None, "resolution": None, "sentiment": None}
            )

    final_audio_df = pd.concat([audio_df.reset_index(drop=True), pd.DataFrame(results)], axis=1)

    output_file = OUTPUT_DATA_DIR / "customer_call_analysis.csv"
    utils.save_dataframe(final_audio_df, output_file)
    print(f"\nAudio results saved to:\n{output_file}")

    print_summary("Files", final_audio_df)

    return final_audio_df


# ============================================================
# Document Pipeline
# ============================================================

def process_document_files(document_prompt):
    """Extract invoice details from every document and save the results to CSV."""
    print("\nDiscovering document files...")
    document_df = utils.discover_files(INPUT_DOCUMENT_DIR, "*.*")
    print(f"Found {len(document_df)} document(s).")

    results = []
    empty_invoice = {"invoice_number": None, "invoice_date": None, "vendor_name": None, "total_amount": None}

    for index, row in tqdm(document_df.iterrows(), total=len(document_df), desc="Processing Documents"):
        try:
            response = document_processor.process_document(
                file_path=row["file_path"],
                prompt=document_prompt,
                response_schema=InvoiceDetails,
            )

            if response["success"]:
                results.append(response["content"].model_dump())
                document_df.loc[index, "status"] = "Completed"
            else:
                results.append(empty_invoice)
                document_df.loc[index, "status"] = "Failed"

        except Exception as e:
            results.append(empty_invoice)
            document_df.loc[index, "status"] = f"Failed: {e}"

    final_document_df = pd.concat([document_df.reset_index(drop=True), pd.DataFrame(results)], axis=1)

    output_file = OUTPUT_DATA_DIR / "customer_document_analysis.csv"
    utils.save_dataframe(final_document_df, output_file)
    print(f"\nDocument results saved to:\n{output_file}")

    print_summary("Documents", final_document_df)

    return final_document_df


# ============================================================
# Pipeline Summary
# ============================================================

def print_pipeline_summary(audio_df, document_df):
    """Print a combined report covering both pipelines plus API usage/cost."""
    summary = cost_tracker.summary()

    print("\n" + "=" * 60)
    print("Overall Pipeline Summary")
    print("=" * 60)

    print("\nAudio Processing")
    print_summary("Files", audio_df)

    print("\nDocument Processing")
    print_summary("Documents", document_df)

    print("\nAPI Usage")
    print(f"Requests         : {summary['total_requests']}")
    print(f"Input Tokens     : {summary['total_input_tokens']:,}")
    print(f"Output Tokens    : {summary['total_output_tokens']:,}")
    print(f"Total Tokens     : {summary['total_tokens']:,}")
    print(f"Estimated Cost   : ${summary['total_cost']:.6f} {summary['currency']}")


# ============================================================
# Main
# ============================================================

def main():
    start_time = utils.current_time()

    try:
        audio_prompt, document_prompt = initialize()

        audio_df = process_audio_files(audio_prompt)
        document_df = process_document_files(document_prompt)

        print_pipeline_summary(audio_df, document_df)

        elapsed_time = utils.calculate_elapsed_time(start_time)
        print(f"\nPipeline completed successfully in {elapsed_time} seconds.")

    except Exception as e:
        print(f"\nPipeline failed.\n{e}")
        raise


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":
    main()