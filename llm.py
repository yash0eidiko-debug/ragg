from functools import lru_cache
from typing import Any

from langfuse import Langfuse
from llama_index.core import Settings as LlamaSettings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.llms.groq import Groq

from config.settings import get_settings


@lru_cache(maxsize=1)
def get_langfuse() -> Langfuse | None:

    settings = get_settings()

    if not (
        settings.langfuse_enabled
        and settings.langfuse_public_key
        and settings.langfuse_secret_key
    ):

        return None

    return Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
        tracing_enabled=True,
    )


class TracedGroq(Groq):

    def complete(
        self,
        prompt: str,
        formatted: bool = False,
        **kwargs: Any,
    ):

        langfuse = get_langfuse()

        if langfuse is None:

            return super().complete(
                prompt,
                formatted=formatted,
                **kwargs,
            )

        with langfuse.start_as_current_observation(
            name="groq-completion",
            as_type="generation",
            input=prompt,
            model=self.model,
            model_parameters={
                "temperature": self.temperature,
            },
        ) as generation:

            try:

                response = super().complete(
                    prompt,
                    formatted=formatted,
                    **kwargs,
                )

                generation.update(
                    output=response.text,
                )

                return response

            except Exception as exc:

                generation.update(
                    level="ERROR",
                    status_message=str(exc),
                )

                raise


@lru_cache(maxsize=1)
def get_llm():

    settings = get_settings()

    return TracedGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0.2,
    )


@lru_cache(maxsize=1)
def get_embed_model():

    settings = get_settings()

    return HuggingFaceEmbedding(
        model_name=settings.embedding_model,
    )


def configure_llamaindex():

    LlamaSettings.llm = get_llm()
    LlamaSettings.embed_model = get_embed_model()