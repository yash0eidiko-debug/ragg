from uuid import uuid4

import streamlit as st

from agents.router import run_agent
from database.repository import (
    add_message,
    create_session,
    get_messages,
)
from memory.manager import MemoryManager
from models.llm import get_langfuse
from ui.sidebar import render_sidebar
from ui.styles import apply_styles
from utils.export import transcript_markdown


st.set_page_config(
    page_title="Enterprise RAG",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


apply_styles()


if "session_id" not in st.session_state:

    session_id = uuid4().hex

    create_session(
        session_id
    )

    st.session_state.session_id = (
        session_id
    )


agent_mode, memory_mode = (
    render_sidebar()
)


st.markdown(
    """
<div class="hero">

<h1>🧠 Enterprise RAG Knowledge Assistant</h1>

<p>
Groq Qwen 3 + LlamaIndex + Qdrant ·
Multi-Agent · Multi-Memory
</p>

</div>
""",
    unsafe_allow_html=True,
)


messages = get_messages(
    st.session_state.session_id
)


for message in messages:

    role = (
        "user"
        if message.role == "user"
        else "assistant"
    )

    with st.chat_message(role):

        st.markdown(
            message.content
        )


prompt = st.chat_input(
    "Ask something about your knowledge base..."
)


if prompt:

    add_message(
        st.session_state.session_id,
        "user",
        prompt,
    )

    with st.chat_message("user"):

        st.markdown(prompt)

    memory = MemoryManager(
        st.session_state.session_id
    )

    context = memory.context(
        memory_mode
    )

    with st.chat_message("assistant"):

        with st.spinner(
            "Thinking..."
        ):

            try:

                langfuse = get_langfuse()

                if langfuse is None:

                    result = run_agent(
                        agent=agent_mode,
                        question=prompt,
                        memory_context=context,
                    )

                else:

                    with langfuse.start_as_current_observation(
                        name="chat-request",
                        as_type="chain",
                        input={
                            "question": prompt,
                            "agent": agent_mode.value,
                            "memory_mode": memory_mode.value,
                        },
                        metadata={
                            "session_id": st.session_state.session_id,
                        },
                    ) as trace:

                        result = run_agent(
                            agent=agent_mode,
                            question=prompt,
                            memory_context=context,
                        )

                        trace.update(
                            output={
                                "answer": result.answer,
                                "source_count": len(result.sources),
                            },
                        )

                st.markdown(
                    result.answer
                )

                st.caption(
                    f"🤖 {result.agent}  ·  "
                    f"🧠 {memory_mode.value}  ·  "
                    f"📚 {len(result.sources)} sources"
                )

                if result.sources:

                    with st.expander(
                        "🔎 Sources"
                    ):

                        for index, source in enumerate(
                            result.sources,
                            1,
                        ):

                            score = (
                                ""
                                if source["score"]
                                is None
                                else
                                f" · score "
                                f"{source['score']}"
                            )

                            st.markdown(
                                f"**{index}. "
                                f"{source['file']}**"
                                f" · page "
                                f"{source['page']}"
                                f"{score}"
                            )

                            st.caption(
                                source["text"]
                                .replace(
                                    "\n",
                                    " ",
                                )
                            )

                memory.save_assistant(
                    result.answer
                )

                memory.refresh_summary()

            except Exception as exc:

                st.error(
                    "Unable to process the request."
                )

                st.exception(exc)

            finally:

                langfuse = get_langfuse()

                if langfuse is not None:

                    langfuse.flush()


current_messages = get_messages(
    st.session_state.session_id
)


if current_messages:

    st.divider()

    export_data = transcript_markdown(
        [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in current_messages
        ]
    )

    st.download_button(
        "⬇️ Export Conversation",
        export_data,
        file_name="conversation.md",
        mime="text/markdown",
    )