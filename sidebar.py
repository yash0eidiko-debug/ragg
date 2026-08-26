from uuid import uuid4

import streamlit as st

from agents.router import AgentMode
from database.repository import (
    create_session,
    delete_session,
    list_sessions,
)
from memory.manager import MemoryMode
from rag.engine import (
    ingest_directory,
    save_uploaded_file,
)


def render_sidebar():

    with st.sidebar:

        st.markdown(
            "# 🧠 Enterprise RAG"
        )

        if st.button(
            "＋ New conversation",
            use_container_width=True,
        ):

            session_id = uuid4().hex

            create_session(
                session_id
            )

            st.session_state.session_id = (
                session_id
            )

            st.rerun()

        sessions = list_sessions()

        if sessions:

            labels = [
                session.title[:40]
                for session in sessions
            ]

            current = next(
                (
                    index
                    for index, session
                    in enumerate(sessions)
                    if session.id
                    == st.session_state.session_id
                ),
                0,
            )

            selected = st.selectbox(
                "Conversation",
                labels,
                index=current,
            )

            selected_session = sessions[
                labels.index(selected)
            ]

            if (
                selected_session.id
                != st.session_state.session_id
            ):

                st.session_state.session_id = (
                    selected_session.id
                )

                st.rerun()

        st.divider()

        agent_value = st.selectbox(
            "🤖 Select Agent",
            [
                item.value
                for item in AgentMode
            ],
        )

        memory_value = st.selectbox(
            "🧠 Memory Mode",
            [
                item.value
                for item in MemoryMode
            ],
            index=4,
        )

        st.session_state.agent_mode = (
            AgentMode(agent_value)
        )

        st.session_state.memory_mode = (
            MemoryMode(memory_value)
        )

        st.divider()

        st.markdown(
            "### 📚 Knowledge Base"
        )

        files = st.file_uploader(
            "Upload documents",
            type=[
                "pdf",
                "txt",
                "md",
                "docx",
                "csv",
                "xlsx",
            ],
            accept_multiple_files=True,
        )

        if files:

            if st.button(
                "⚡ Index Documents",
                use_container_width=True,
            ):

                for uploaded in files:

                    save_uploaded_file(
                        uploaded
                    )

                with st.spinner(
                    "Creating embeddings and indexing..."
                ):

                    count = (
                        ingest_directory()
                    )

                st.success(
                    f"{count} document(s) indexed."
                )

        st.divider()

        if st.button(
            "🗑️ Delete Conversation",
            use_container_width=True,
        ):

            delete_session(
                st.session_state.session_id
            )

            session_id = uuid4().hex

            create_session(
                session_id
            )

            st.session_state.session_id = (
                session_id
            )

            st.rerun()

        return (
            st.session_state.agent_mode,
            st.session_state.memory_mode,
        )