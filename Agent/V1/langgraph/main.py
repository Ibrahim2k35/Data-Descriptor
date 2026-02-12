import sys
import os

# Add the project root to the Python path so relative imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from Agent.V1.langgraph.graph import run_graph


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_excel_file>")
        print("Example: python main.py data/sales_report.xlsx")
        sys.exit(1)

    file_path = sys.argv[1]

    if not os.path.exists(file_path):
        print(f"❌ Error: File not found: {file_path}")
        sys.exit(1)

    if not file_path.lower().endswith((".xlsx", ".xls")):
        print(f"❌ Error: File must be an Excel file (.xlsx or .xls)")
        sys.exit(1)

    output_path = run_graph(file_path)
    print(f"📄 JSON report: {output_path}")


if __name__ == "__main__":
    main()
