from dataclasses import dataclass
from enum import Enum

from llama_index.core import PromptTemplate

from models.llm import get_llm
from rag.engine import query_rag


class AgentMode(str, Enum):

    RAG = "RAG Agent"

    DOCUMENT = "Document Analyst"

    RESEARCH = "Research Agent"

    HYBRID = "Hybrid Agent"


@dataclass
class AgentResult:

    answer: str
    sources: list[dict]
    agent: str


def run_agent(
    agent: AgentMode,
    question: str,
    memory_context: str,
):

    contextual_question = question

    if memory_context:

        contextual_question = f"""
Conversation context:

{memory_context}

Current user question:

{question}
"""

    rag_result = query_rag(
        contextual_question
    )

    sources = rag_result["sources"]

    if agent == AgentMode.RAG:

        return AgentResult(
            answer=rag_result["answer"],
            sources=sources,
            agent=agent.value,
        )

    if agent == AgentMode.DOCUMENT:

        instruction = """
Answer only from the retrieved documents.
If the documents do not contain enough
information, say that clearly.
"""

    elif agent == AgentMode.RESEARCH:

        instruction = """
Analyze the retrieved information deeply.
Combine relevant evidence and provide a
structured answer. Never invent facts.
"""

    else:

        instruction = """
Use retrieved documents as the primary
source. If the documents are insufficient,
clearly distinguish document evidence from
general knowledge.
"""

    prompt = PromptTemplate(
        """
You are an enterprise knowledge assistant.

{instruction}

Conversation memory:
{memory}

Retrieved answer/context:
{context}

Question:
{question}

Return a clear, accurate answer.
Use markdown where useful.
"""
    )

    result = get_llm().complete(
        prompt.format(
            instruction=instruction,
            memory=(
                memory_context
                or "No memory."
            ),
            context=rag_result["answer"],
            question=question,
        )
    )

    return AgentResult(
        answer=str(result).strip(),
        sources=sources,
        agent=agent.value,
    )