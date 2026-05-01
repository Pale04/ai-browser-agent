import json

from langchain_core.messages import HumanMessage

from .config import llm
from .state import WebScrapingState


def extract_urls_from_prompt(state: WebScrapingState) -> dict:
    prompt = (
        "You are a URL extractor assistant."
        "Your goal is to just extract all URLs in the following question."
        "You have to just output URLs in a json with a list. Do not add extra comments or md format"
        'Example of output: { "urls": ["url1", "url2", "url3"] }'
        'Example when there are no urls: { "urls": []}'
        f"Question: {state.query}"
    )

    response = llm.invoke([HumanMessage(content=prompt)]).content
    try:
        urls_list = json.loads(response)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {response}\n {e}")
        return {"urls": []}

    return {"urls": urls_list["urls"]}


def handle_url_no_available(state: WebScrapingState) -> dict:
    prompt = f"""
  Your task is to tell to user that their provided URL can't be reached (There could be no url)
  Based on the URL and the situation, briefly suggest some actions that can be taken to resolve the issue.
  If the URLs list is empty just shortly tell that user needs to provide an URL to resolver their instruction and do not add extra advice.
  URLS: {state.urls}\n
  """
    return {"summary": llm.invoke([HumanMessage(content=prompt)]).content}


def handle_no_content_found(state: WebScrapingState) -> dict:
    prompt = f"""
  Your task is to tell to user that their questions can't be answered with the website they provided.
  Based on the query and the situation, briefly suggest some actions that can be taken to obtain the desire answer.
  Query: {state.query}
  """
    return {"summary": llm.invoke([HumanMessage(content=prompt)]).content}


def extract_desired_action(user_prompt: str) -> str:
    prompt = f"""
  Identify the desired action of the following promp. It only can be 'summarize_text' or 'answer_question'.
  If you can't identify the desired task just say 'summarize_text'.
  Your output only can be 'summarize_text' or 'answer_question'. Do not add extra comments or format.
  Prompt: {user_prompt}"""
    return llm.invoke([HumanMessage(content=prompt)]).content.strip().lower()
