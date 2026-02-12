import os
import json
import pandas as pd
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

from .prompts import DATA_READER_PROMPT, REPORT_GENERATOR_PROMPT

load_dotenv()

CHUNK_SIZE = 100

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.1,
    api_key=os.getenv("GROQ_API_KEY"),
)


def data_reader_node(state: dict) -> dict:
    """
    Reads an Excel file in chunks of 100 rows, sends each chunk to the LLM
    for analysis, and accumulates chunk summaries in a temp JSON file.
    """
    file_path = state["file_path"]
    
    # Load the Excel file
    df = pd.read_excel(file_path)
    total_rows, total_columns = df.shape
    
    # Extract column metadata
    column_metadata = "\n".join(
        f"- {col}: {dtype}" for col, dtype in zip(df.columns, df.dtypes)
    )
    
    # Prepare temp JSON path
    file_dir = os.path.dirname(os.path.abspath(file_path))
    file_base = os.path.splitext(os.path.basename(file_path))[0]
    temp_json_path = os.path.join(file_dir, f"{file_base}_temp.json")
    
    # Initialize temp JSON file
    temp_data = {
        "file_name": os.path.basename(file_path),
        "total_rows": int(total_rows),
        "total_columns": int(total_columns),
        "column_metadata": column_metadata,
        "chunk_summaries": [],
    }
    
    previous_summary = ""
    chunk_summaries = []
    
    # Process in chunks of 100 rows
    for start_idx in range(0, total_rows, CHUNK_SIZE):
        end_idx = min(start_idx + CHUNK_SIZE, total_rows)
        chunk = df.iloc[start_idx:end_idx]
        
        chunk_number = (start_idx // CHUNK_SIZE) + 1
        total_chunks = (total_rows + CHUNK_SIZE - 1) // CHUNK_SIZE
        
        print(f"  📊 Processing chunk {chunk_number}/{total_chunks} (rows {start_idx + 1}-{end_idx})...")
        
        # Build the human message with chunk data
        human_message = f"""## Dataset Info
- File: {os.path.basename(file_path)}
- Total rows: {total_rows}, Total columns: {total_columns}
- Current chunk: rows {start_idx + 1} to {end_idx} (chunk {chunk_number}/{total_chunks})

## Column Metadata
{column_metadata}

## Current Chunk Data
{chunk.to_string(index=False)}

## Previous Summary
{previous_summary if previous_summary else "This is the first chunk — no previous summary."}
"""
        
        # Invoke the LLM
        response = llm.invoke([
            SystemMessage(content=DATA_READER_PROMPT),
            HumanMessage(content=human_message),
        ])
        
        chunk_summary = response.content
        previous_summary = chunk_summary
        chunk_summaries.append(chunk_summary)
        
        # Append to temp JSON
        temp_data["chunk_summaries"].append({
            "chunk_number": chunk_number,
            "rows": f"{start_idx + 1}-{end_idx}",
            "summary": chunk_summary,
        })
        
        with open(temp_json_path, "w", encoding="utf-8") as f:
            json.dump(temp_data, f, indent=2, ensure_ascii=False)
    
    print(f"  ✅ All {total_chunks} chunks processed. Temp file saved to: {temp_json_path}")
    
    return {
        "chunk_summaries": chunk_summaries,
        "temp_json_path": temp_json_path,
    }


def report_generator_node(state: dict) -> dict:
    """
    Reads chunk summaries from the temp JSON file and generates the final
    comprehensive JSON report.
    """
    temp_json_path = state["temp_json_path"]
    file_path = state["file_path"]
    
    # Read chunk summaries from temp JSON
    with open(temp_json_path, "r", encoding="utf-8") as f:
        temp_data = json.load(f)
    
    # Combine all chunk summaries into one context
    combined_summaries = "\n\n---\n\n".join(
        f"### Chunk {cs['chunk_number']} (Rows {cs['rows']})\n{cs['summary']}"
        for cs in temp_data["chunk_summaries"]
    )
    
    file_name = temp_data["file_name"]
    total_rows = temp_data["total_rows"]
    total_columns = temp_data["total_columns"]
    column_metadata = temp_data["column_metadata"]
    
    print(f"  📝 Generating comprehensive report for '{file_name}'...")
    
    human_message = f"""## Dataset Info
- File: {file_name}
- Total rows: {total_rows}, Total columns: {total_columns}

## Column Metadata
{column_metadata}

## Accumulated Chunk Summaries
{combined_summaries}

Generate the comprehensive JSON report now."""
    
    # Invoke the LLM
    response = llm.invoke([
        SystemMessage(content=REPORT_GENERATOR_PROMPT),
        HumanMessage(content=human_message),
    ])
    
    # Parse the JSON response
    report_text = response.content.strip()
    
    # Clean up any markdown fences if the LLM adds them
    if report_text.startswith("```"):
        lines = report_text.split("\n")
        report_text = "\n".join(lines[1:-1])
    
    try:
        report_json = json.loads(report_text)
    except json.JSONDecodeError:
        # If JSON parsing fails, wrap the raw text
        report_json = {
            "file_name": file_name,
            "error": "Failed to parse LLM response as JSON",
            "raw_response": report_text,
        }
    
    # Write the final JSON report
    file_dir = os.path.dirname(os.path.abspath(file_path))
    file_base = os.path.splitext(os.path.basename(file_path))[0]
    output_path = os.path.join(file_dir, f"{file_base}.json")
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report_json, f, indent=2, ensure_ascii=False)
    
    # Clean up temp JSON
    if os.path.exists(temp_json_path):
        os.remove(temp_json_path)
        print(f"  🗑️  Cleaned up temp file: {temp_json_path}")
    
    print(f"  ✅ Report saved to: {output_path}")
    
    return {
        "output_path": output_path,
    }
