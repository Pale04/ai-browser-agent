import gradio as gr

from .graph import graph
from .utils import extract_desired_action


def run_browser_agent(target_url: str, user_query: str):
    initial_state = {
        "query": f"{user_query} {target_url}",
        "action": extract_desired_action(user_query),
        "urls": [],
        "extracted_content": [],
        "useful_links": [],
        "summary": None,
        "depth_level": 0,
    }

    try:
        final_state = graph.invoke(initial_state)
        summary = final_state.get("summary") or "No summary generated."

        visited_urls = final_state.get("visited_urls", [])
        if visited_urls:
            visited_list = "\n".join(f"- {url}" for url in visited_urls)
            log_output = f"Pages Scanned ({len(visited_urls)}):\n{visited_list}"
        else:
            log_output = "No pages scanned."

        return summary, log_output

    except Exception as e:
        return f"Error: {e}", "The agent failed to complete the task."


def build_ui() -> gr.Blocks:
    with gr.Blocks() as demo:
        gr.Markdown("# AI Browser Agent")
        gr.Markdown("### You can ask for summarization or information extraction from any website. Just provide the URL and your query.")

        with gr.Row():
            with gr.Row(scale=1):
                with gr.Column():
                    url_input = gr.Textbox(
                        label="Initial URL",
                        placeholder="https://example.com",
                    )
                    query_input = gr.Textbox(
                        label="Your Question/Instruction",
                        placeholder="e.g., Extract contact details of the company",
                        lines=5,
                    )
                    submit_btn = gr.Button("Start", variant="primary")
                with gr.Column():
                    gr.Markdown("### Path taken by the agent")
                    logs_output = gr.Markdown("")

            with gr.Column(scale=2):
                with gr.Tab("Conversation"):
                    summary_output = gr.Markdown("### New conversation started")

        submit_btn.click(
            fn=run_browser_agent,
            inputs=[url_input, query_input],
            outputs=[summary_output, logs_output],
        )

    return demo


def launch(**launch_kwargs) -> None:
    demo = build_ui()
    demo.launch(**launch_kwargs, theme=gr.themes.Soft())
