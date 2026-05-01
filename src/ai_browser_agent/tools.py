import json

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool

from .config import llm
from .content import extract_pure_main_content
from .state import WebScrapingState


@tool
def attend_query_tool(query: str, content: str) -> dict:
    """Analyze a given content and attempts to answer a query."""
    relevant_context = extract_pure_main_content(content)

    prompt = (
        "Using ONLY the context provided and no prior knowledge, to answer the question."
        "If the context does not contain the answer, respond exactly with: "
        "'I_DO_NOT_HAVE_ENOUGH_INFORMATION'."
        f"Query: {query}\n"
        f"Context: {relevant_context}"
    )
    response = llm.invoke([HumanMessage(content=prompt)]).content

    if "I_DO_NOT_HAVE_ENOUGH_INFORMATION" not in response:
        return {"summary": response}
    return {}


def attend_query(state: WebScrapingState) -> dict:
    return attend_query_tool.invoke(
        {"query": state.query, "content": state.extracted_content[-1]}
    )


@tool
def identify_useful_link_tool(query: str, candidate_links: list[str]) -> dict:
    """Identify the most likely relevant link for answering a question based on its URL and description."""
    prompt = (
        "Your goal is to just extract one URL of the following URLs list and such URL needs to be "
        "the most probably useful page for answering the question."
        "I provided a list with pairs of URL and description.\n"
        "You have to just output the choosen URL in a json object. Do not add extra format or comments."
        'Example of output: { "link": "https://colab.research.google" }'
        'Example when there are no urls: { "link": "" }'
        f"Question: {query}\n"
        f"Candidate links: {candidate_links}\n"
    )

    response = llm.invoke([HumanMessage(content=prompt)]).content
    try:
        json_response = json.loads(response)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {response}\n {e}")
        return {"urls": []}

    if json_response["link"] != "":
        return {"urls": [json_response["link"]]}
    return {"urls": []}


def identify_useful_link(state: WebScrapingState) -> dict:
    return identify_useful_link_tool.invoke(
        {"query": state.query, "candidate_links": state.useful_links}
    )


@tool
def summarization_tool(query: str, content: list[str]) -> dict:
    """Summarize a large text"""
    md_content = extract_pure_main_content(content[len(content) - 1])
    prompt = (
        "Summarize the following text and capture the main ideas, formatting the text with markdown."
        "Consider it has the content of a web page, so ignore irrelevant things like scripts, "
        "configurations, etc."
        "Also, refer the text itself as 'web page'."
        f"Content:\n {md_content}"
    )
    return {"summary": llm.invoke([HumanMessage(content=prompt)]).content}


def summarize_text(state: WebScrapingState) -> dict:
    return summarization_tool.invoke(
        {"query": state.query, "content": state.extracted_content}
    )
