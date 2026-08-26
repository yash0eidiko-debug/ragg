from datetime import datetime, timezone

from sqlalchemy import delete, select

from database.db import (
    ChatMessage,
    ChatSession,
    MemorySummary,
    db_session,
)


def create_session(
    session_id: str,
    title: str = "New conversation",
):

    with db_session() as db:

        db.add(
            ChatSession(
                id=session_id,
                title=title,
            )
        )

        db.commit()


def list_sessions(limit: int = 30):

    with db_session() as db:

        query = (
            select(ChatSession)
            .order_by(
                ChatSession.updated_at.desc()
            )
            .limit(limit)
        )

        return list(
            db.scalars(query)
        )


def get_messages(
    session_id: str,
    limit: int | None = None,
):

    with db_session() as db:

        query = (
            select(ChatMessage)
            .where(
                ChatMessage.session_id
                == session_id
            )
            .order_by(
                ChatMessage.created_at.asc()
            )
        )

        rows = list(
            db.scalars(query)
        )

        if limit:

            return rows[-limit:]

        return rows


def add_message(
    session_id: str,
    role: str,
    content: str,
):

    with db_session() as db:

        db.add(
            ChatMessage(
                session_id=session_id,
                role=role,
                content=content,
            )
        )

        session = db.get(
            ChatSession,
            session_id,
        )

        if session:

            session.updated_at = (
                datetime.now(
                    timezone.utc
                )
            )

            if (
                role == "user"
                and session.title
                == "New conversation"
            ):

                session.title = (
                    content[:70].strip()
                    or "New conversation"
                )

        db.commit()


def get_summary(
    session_id: str,
):

    with db_session() as db:

        row = db.get(
            MemorySummary,
            session_id,
        )

        if row:

            return row.summary

        return ""


def save_summary(
    session_id: str,
    summary: str,
):

    with db_session() as db:

        row = db.get(
            MemorySummary,
            session_id,
        )

        if row:

            row.summary = summary

        else:

            db.add(
                MemorySummary(
                    session_id=session_id,
                    summary=summary,
                )
            )

        db.commit()


def delete_session(
    session_id: str,
):

    with db_session() as db:

        db.execute(
            delete(ChatMessage).where(
                ChatMessage.session_id
                == session_id
            )
        )

        db.execute(
            delete(MemorySummary).where(
                MemorySummary.session_id
                == session_id
            )
        )

        db.execute(
            delete(ChatSession).where(
                ChatSession.id
                == session_id
            )
        )

        db.commit()