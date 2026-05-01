from langgraph.graph import END, START, StateGraph

from .browser import extract_content_from_web_page
from .content import identify_links_from_html, is_url_reachable
from .state import WebScrapingState
from .tools import attend_query, identify_useful_link, summarize_text
from .utils import (
    extract_urls_from_prompt,
    handle_no_content_found,
    handle_url_no_available,
)


def build_graph():
    graph_builder = StateGraph(WebScrapingState)

    graph_builder.add_node("extract_urls", extract_urls_from_prompt)
    graph_builder.add_node("extract_content_from_web_page", extract_content_from_web_page)
    graph_builder.add_node("summarize_text", summarize_text)
    graph_builder.add_node("answer_question", attend_query)
    graph_builder.add_node("handle_url_no_available", handle_url_no_available)
    graph_builder.add_node("extract_links_from_text", identify_links_from_html)
    graph_builder.add_node("identify_useful_link", identify_useful_link)
    graph_builder.add_node("handle_no_content_found", handle_no_content_found)

    graph_builder.add_edge(START, "extract_urls")

    def check_url_availability(state: WebScrapingState) -> str:
        if state.urls and len(state.urls) > 0 and is_url_reachable(state.urls[0]):
            return "extract_content_from_web_page"
        return "handle_url_no_available"

    graph_builder.add_conditional_edges(
        "extract_urls",
        check_url_availability,
        {
            "extract_content_from_web_page": "extract_content_from_web_page",
            "handle_url_no_available": "handle_url_no_available",
        },
    )

    def check_desired_task(state: WebScrapingState) -> str:
        return state.action

    graph_builder.add_conditional_edges(
        "extract_content_from_web_page",
        check_desired_task,
        {
            "summarize_text": "summarize_text",
            "answer_question": "answer_question",
        },
    )

    def check_further_navigation_is_needed(state: WebScrapingState) -> str:
        if state.depth_level <= 2 and state.summary is None:
            return "extract_links_from_text"
        if state.depth_level > 3 and state.summary is None:
            return "handle_no_content_found"
        return "end"

    graph_builder.add_conditional_edges(
        "answer_question",
        check_further_navigation_is_needed,
        {
            "extract_links_from_text": "extract_links_from_text",
            "handle_no_content_found": "handle_no_content_found",
            "end": END,
        },
    )

    graph_builder.add_edge("extract_links_from_text", "identify_useful_link")

    def check_further_navigation_is_possible(state: WebScrapingState) -> str:
        if state.urls and len(state.urls) > 0:
            return "extract_content_from_web_page"
        return "end"

    graph_builder.add_conditional_edges(
        "identify_useful_link",
        check_further_navigation_is_possible,
        {
            "extract_content_from_web_page": "extract_content_from_web_page",
            "end": END,
        },
    )

    graph_builder.add_edge("handle_no_content_found", END)
    graph_builder.add_edge("summarize_text", END)
    graph_builder.add_edge("handle_url_no_available", END)

    return graph_builder.compile()


graph = build_graph()
