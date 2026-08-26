from enum import Enum

from database.repository import (
    add_message,
    get_messages,
    get_summary,
    save_summary,
)
from models.llm import get_llm


class MemoryMode(str, Enum):

    NONE = "No Memory"

    BUFFER = "Buffer Memory"

    WINDOW = "Window Memory"

    SUMMARY = "Summary Memory"

    HYBRID = "Summary + Recent"

    PERSISTENT = "Persistent Memory"


class MemoryManager:

    def __init__(
        self,
        session_id: str,
        window_size: int = 6,
    ):

        self.session_id = session_id
        self.window_size = window_size

    def save_assistant(
        self,
        content: str,
    ):

        add_message(
            self.session_id,
            "assistant",
            content,
        )

    def context(
        self,
        mode: MemoryMode,
    ):

        if mode == MemoryMode.NONE:

            return ""

        if mode == MemoryMode.WINDOW:

            return self._format(
                get_messages(
                    self.session_id,
                    self.window_size,
                )
            )

        if mode == MemoryMode.BUFFER:

            return self._format(
                get_messages(
                    self.session_id
                )
            )

        summary = get_summary(
            self.session_id
        )

        recent = self._format(
            get_messages(
                self.session_id,
                self.window_size,
            )
        )

        if mode == MemoryMode.SUMMARY:

            return (
                "Conversation summary:\n"
                + (
                    summary
                    or "No summary available."
                )
            )

        if mode == MemoryMode.HYBRID:

            return (
                "Conversation summary:\n"
                + (
                    summary
                    or "No summary available."
                )
                + "\n\nRecent messages:\n"
                + (
                    recent
                    or "No recent messages."
                )
            )

        if mode == MemoryMode.PERSISTENT:

            return (
                "Persistent conversation history:\n"
                + (
                    recent
                    or "No previous messages."
                )
                + "\n\nLong-term summary:\n"
                + (
                    summary
                    or "No summary available."
                )
            )

        return ""

    def refresh_summary(self):

        messages = get_messages(
            self.session_id
        )

        if len(messages) < 2:

            return

        transcript = self._format(
            messages[-20:]
        )

        previous = get_summary(
            self.session_id
        )

        prompt = f"""
Create an updated factual summary of this
conversation.

Preserve important:

- user goals
- preferences
- decisions
- facts
- unresolved questions

Do not invent information.

Previous summary:
{previous or "(none)"}

Recent conversation:
{transcript}

Return only the updated summary.
"""

        result = get_llm().complete(
            prompt
        )

        save_summary(
            self.session_id,
            str(result).strip(),
        )

    @staticmethod
    def _format(messages):

        return "\n".join(
            (
                f"{message.role.upper()}: "
                f"{message.content}"
            )
            for message in messages
        )