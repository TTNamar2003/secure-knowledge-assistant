import os

from pathlib import Path



import gradio as gr



from src.demo.clients import (

    ask_question_detail,

    call_mcp_tool,

    demo_api_base_url,

    demo_mcp_base_url,

    format_client_error,

)

from src.demo.eval_runner import run_evaluation_suite

from src.demo.live_eval_log import (

    EVAL_DISPLAY_COLUMNS,

    build_live_eval_row,

    format_row_detail,

    rows_to_dataframe_values,

    summarize_live_rows,

)



MODES = ["REST API (/ask)", "MCP tools", "Evaluation"]

MCP_TOOLS = ["search_knowledge", "get_document_section", "list_sources"]

PROJECT_ROOT = Path(__file__).resolve().parent

LANGGRAPH_IMAGE = PROJECT_ROOT / "docs" / "langgraph_agent.png"

EVAL_TEAM_FILTER = ["All", "hr", "finance", "general"]

_batch_rows_cache: list[dict] = []





def switch_mcp_tool(tool_name: str):

    is_search = tool_name == "search_knowledge"

    is_section = tool_name == "get_document_section"

    return (

        gr.update(visible=is_search),

        gr.update(visible=is_section),

        gr.update(visible=is_section),

    )





def chat_ask(

    message: str,

    history: list | None,

    api_key: str,

    live_rows: list | None,

):

    live_rows = list(live_rows or [])

    if not message or not message.strip():

        return history or [], "", live_rows, rows_to_dataframe_values(live_rows), summarize_live_rows(live_rows)



    stripped = message.strip()

    try:

        api_body = ask_question_detail(

            demo_api_base_url(), stripped, api_key

        )

        answer = str(api_body.get("answer", ""))

        live_rows.append(build_live_eval_row(stripped, api_body, None))

    except Exception as error:

        err = format_client_error(error)

        answer = f"Error: {err}"

        live_rows.append(build_live_eval_row(stripped, None, err))



    messages = list(history or [])

    messages.append({"role": "user", "content": stripped})

    messages.append({"role": "assistant", "content": answer})

    return (

        messages,

        "",

        live_rows,

        rows_to_dataframe_values(live_rows),

        summarize_live_rows(live_rows),

    )





def run_mcp_tool(

    tool_name: str,

    api_key: str,

    search_question: str,

    document_id: str,

    section_path: str,

):

    arguments = {}

    if tool_name == "search_knowledge":

        if not search_question or not search_question.strip():

            return "Enter a question for search_knowledge."

        arguments = {"question": search_question.strip()}

    elif tool_name == "get_document_section":

        if not document_id.strip() or not section_path.strip():

            return "Enter both document_id and section_path."

        arguments = {

            "document_id": document_id.strip(),

            "section_path": section_path.strip(),

        }



    try:

        return call_mcp_tool(

            demo_mcp_base_url(), tool_name, arguments, api_key

        )

    except Exception as error:

        return f"Error: {format_client_error(error)}"





def _batch_summary_markdown(result: dict) -> str:

    return (

        f"**Cases run:** {result['total']}  \n"

        f"**Rule pass:** {result['rule_passed']} "

        f"({result['rule_pass_rate']:.1f}%)  \n"

        f"**Judge pass:** {result['judge_passed']} "

        f"({result['judge_pass_rate']:.1f}%)"

    )





def run_eval_ui(team_filter: str, progress=gr.Progress()):

    global _batch_rows_cache



    def on_progress(current: int, total: int, question: str) -> None:

        progress(current / max(total, 1), desc=question[:60])



    try:

        result = run_evaluation_suite(

            progress_callback=on_progress,

            team_filter=team_filter,

        )

    except Exception as error:

        msg = format_client_error(error)

        return f"Dataset run failed: {msg}", [], ""



    _batch_rows_cache = result["rows"]

    table = rows_to_dataframe_values(result["rows"])

    return _batch_summary_markdown(result), table, ""





def show_live_detail(evt: gr.SelectData, live_rows: list | None):

    rows = live_rows or []

    if evt is None or not rows:

        return ""

    row_index = evt.index[0] if isinstance(evt.index, (list, tuple)) else evt.index

    if row_index is None or row_index >= len(rows):

        return ""

    return format_row_detail(rows[row_index])





def show_batch_detail(evt: gr.SelectData):

    global _batch_rows_cache

    if evt is None or not _batch_rows_cache:

        return ""

    row_index = evt.index[0] if isinstance(evt.index, (list, tuple)) else evt.index

    if row_index is None or row_index >= len(_batch_rows_cache):

        return ""

    return format_row_detail(_batch_rows_cache[row_index])





def build_demo() -> gr.Blocks:

    status = (

        f"API: {demo_api_base_url()}  |  MCP: {demo_mcp_base_url()}/mcp"

    )

    graph_path = str(LANGGRAPH_IMAGE) if LANGGRAPH_IMAGE.is_file() else None



    with gr.Blocks(title="Secure Knowledge Assistant") as demo:

        live_eval_state = gr.State([])



        gr.Markdown("# Secure Knowledge Assistant — Demo")



        with gr.Row():

            with gr.Column(scale=1, min_width=280):

                gr.Markdown("### Settings")

                mode = gr.Radio(

                    MODES,

                    value=MODES[0],

                    label="Interface",

                )

                api_key = gr.Textbox(

                    label="X-API-Key",

                    type="password",

                    placeholder="HR, Finance, or General team key",

                    info=(

                        "Sent as the X-API-Key header to the API and MCP servers. "

                        "REST chats are logged under Evaluation (Live REST Q&A)."

                    ),

                )

                gr.Markdown(f"<small>{status}</small>")



                with gr.Group(visible=False) as eval_sidebar:

                    gr.Markdown("### Dataset batch")

                    eval_team = gr.Dropdown(

                        EVAL_TEAM_FILTER,

                        value="All",

                        label="Filter by team",

                    )

                    eval_run = gr.Button(

                        "Run evaluation",

                        variant="primary",

                    )

                    eval_summary = gr.Markdown(

                        "_Click Run evaluation for the fixed test dataset._"

                    )

                    if graph_path:

                        gr.Image(

                            value=graph_path,

                            label="LangGraph agent flow",

                            show_label=True,

                            interactive=False,

                        )

                    else:

                        gr.Markdown(

                            "_Run `python scripts/export_langgraph_diagram.py` "

                            "to generate `docs/langgraph_agent.png`._"

                        )



            with gr.Column(scale=3):

                with gr.Group(visible=True) as ask_panel:

                    gr.Markdown(

                        "### REST API — `POST /ask`\n"

                        "Full LangGraph pipeline: retrieval, evidence check, "

                        "answer generation, and LLM judge. Each message is "

                        "logged in **Evaluation → Live REST Q&A**."

                    )

                    ask_chat = gr.Chatbot(height=420, label="Conversation")

                    with gr.Row():

                        ask_input = gr.Textbox(

                            placeholder="Ask about leave, expenses, IT security...",

                            show_label=False,

                            scale=4,

                        )

                        ask_btn = gr.Button("Send", scale=1, variant="primary")



                with gr.Group(visible=False) as mcp_panel:

                    gr.Markdown(

                        "### MCP tools\n"

                        "Raw tool output (chunks/metadata). "

                        "Unlike `/ask`, this does not run answer generation."

                    )

                    mcp_tool = gr.Dropdown(

                        MCP_TOOLS,

                        value=MCP_TOOLS[0],

                        label="Tool",

                    )

                    mcp_search_question = gr.Textbox(

                        label="Question",

                        placeholder="What is the current annual leave entitlement?",

                        visible=True,

                    )

                    mcp_document_id = gr.Textbox(

                        label="document_id",

                        placeholder="hr-leave-policy",

                        visible=False,

                    )

                    mcp_section_path = gr.Textbox(

                        label="section_path",

                        placeholder="Leave Policy > Annual Leave",

                        visible=False,

                    )

                    mcp_run = gr.Button("Run tool", variant="primary")

                    mcp_output = gr.Code(

                        label="Result",

                        language="json",

                        lines=20,

                    )



                with gr.Group(visible=False) as eval_panel:

                    gr.Markdown("### Live REST Q&A")

                    live_summary = gr.Markdown(

                        "_No REST questions logged yet. Chat in REST API mode first._"

                    )

                    live_eval_table = gr.Dataframe(

                        headers=EVAL_DISPLAY_COLUMNS,

                        datatype=["str"] * len(EVAL_DISPLAY_COLUMNS),

                        label="Live log",

                        interactive=False,

                        wrap=True,

                    )

                    live_detail = gr.Markdown(

                        "_Select a live row for full details._"

                    )



                    gr.Markdown(

                        "### Dataset evaluation\n"

                        "Fixed test cases from `scripts/evaluation_dataset.py` "

                        "(use **Run evaluation** in the sidebar)."

                    )

                    eval_table = gr.Dataframe(

                        headers=EVAL_DISPLAY_COLUMNS,

                        datatype=["str"] * len(EVAL_DISPLAY_COLUMNS),

                        label="Dataset results",

                        interactive=False,

                        wrap=True,

                    )

                    batch_detail = gr.Markdown(

                        "_Select a dataset row for full details._"

                    )



        def on_mode_change(selected_mode):

            is_ask = selected_mode == MODES[0]

            is_mcp = selected_mode == MODES[1]

            is_eval = selected_mode == MODES[2]

            return (

                gr.update(visible=is_ask),

                gr.update(visible=is_mcp),

                gr.update(visible=is_eval),

                gr.update(visible=is_eval),

            )



        mode.change(

            on_mode_change,

            inputs=mode,

            outputs=[ask_panel, mcp_panel, eval_panel, eval_sidebar],

        )

        mcp_tool.change(

            switch_mcp_tool,

            inputs=mcp_tool,

            outputs=[

                mcp_search_question,

                mcp_document_id,

                mcp_section_path,

            ],

        )



        ask_outputs = [

            ask_chat,

            ask_input,

            live_eval_state,

            live_eval_table,

            live_summary,

        ]

        ask_btn.click(

            chat_ask,

            inputs=[ask_input, ask_chat, api_key, live_eval_state],

            outputs=ask_outputs,

        )

        ask_input.submit(

            chat_ask,

            inputs=[ask_input, ask_chat, api_key, live_eval_state],

            outputs=ask_outputs,

        )

        mcp_run.click(

            run_mcp_tool,

            inputs=[

                mcp_tool,

                api_key,

                mcp_search_question,

                mcp_document_id,

                mcp_section_path,

            ],

            outputs=mcp_output,

        )

        eval_run.click(

            run_eval_ui,

            inputs=[eval_team],

            outputs=[eval_summary, eval_table, batch_detail],

        )

        live_eval_table.select(

            show_live_detail,

            inputs=[live_eval_state],

            outputs=live_detail,

        )

        eval_table.select(show_batch_detail, outputs=batch_detail)



    return demo





if __name__ == "__main__":

    port = int(os.getenv("DEMO_PORT", "7860"))

    build_demo().launch(

        server_name="0.0.0.0",

        server_port=port,

    )
