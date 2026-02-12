from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END

from .nodes import data_reader_node, report_generator_node


class GraphState(TypedDict):
    """State schema for the Data Descriptor agent graph."""
    file_path: str
    chunk_summaries: list[str]
    temp_json_path: str
    output_path: str


def build_graph():
    """Build and compile the LangGraph for data description."""
    graph_builder = StateGraph(GraphState)

    # Add nodes
    graph_builder.add_node("data_reader", data_reader_node)
    graph_builder.add_node("report_generator", report_generator_node)

    # Wire the graph: START → data_reader → report_generator → END
    graph_builder.add_edge(START, "data_reader")
    graph_builder.add_edge("data_reader", "report_generator")
    graph_builder.add_edge("report_generator", END)

    return graph_builder.compile()


# Compile the graph
graph = build_graph()


def run_graph(file_path: str) -> str:
    """
    Run the data descriptor graph on an Excel file.
    
    Args:
        file_path: Path to the Excel file to analyze.
        
    Returns:
        Path to the generated JSON report.
    """
    print(f"\n🚀 Starting Data Descriptor Agent")
    print(f"   File: {file_path}\n")

    result = graph.invoke({
        "file_path": file_path,
        "chunk_summaries": [],
        "temp_json_path": "",
        "output_path": "",
    })

    output_path = result["output_path"]
    print(f"\n🎉 Analysis complete! Report saved to: {output_path}\n")
    return output_path
