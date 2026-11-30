"""
Define the Errors for the Data Pipeline

-
"""

__all__: list[str] = [
    "CapstoneError",
    "SproutError",
    #
    "GrokError",
    "GeminiError",
    "DummiError",
    #
    "TaskRaiser",
    "ApiRaiser",
]


from sstcore.port._error import RaiserField, RaiserMeta, RaiserParams

from ._base import ApiCallError, SachmisTaskError


class CapstoneError(SachmisTaskError):
    """Observe the Main Routing Point of the Project"""


class SproutError(SachmisTaskError):
    """Track Position of Global Data Connector"""


class GrokError(ApiCallError):
    """Attach Model specific information to hook"""


class GeminiError(ApiCallError):
    """Attach Model specific information to hook"""


class DummiError(ApiCallError):
    """Attach at least 1 Funny Statistic"""


class TaskRaiser(metaclass=RaiserMeta):
    """Raisers for task routing and Sprout coordination."""

    _error = SachmisTaskError

    capstone = RaiserField[[str]](
        RuntimeError,
        "Capstone routing failed: {detail}",
        test_input=("No active route registered for task",),
        sst_error=CapstoneError,
    )
    sprout = RaiserField[[str]](
        RuntimeError,
        "Sprout connector failed: {detail}",
        test_input=("Sprout handle closed before commit",),
        sst_error=SproutError,
    )


class ApiRaiser(metaclass=RaiserMeta):
    """Raisers for LLM API calls across providers."""

    _error = ApiCallError

    @RaiserField.deco(
        RuntimeError,
        "{provider} API failed for {model}: {detail}",
        test_input=("Gemini", "gemini-2.5-pro", "rate limit exceeded"),
    )
    def request_failed(
        provider: str,  # noqa: N805
        model: str,
        detail: str,
        /,
        *,
        request_id: str | None = None,
        retry_after: float | None = None,
    ) -> RaiserParams:
        extra: dict[str, object] = {"provider": provider, "model": model}
        if request_id is not None:
            extra["request_id"] = request_id
        if retry_after is not None:
            extra["retry_after"] = retry_after
        return RaiserParams.create(
            text_kwargs={
                "provider": provider,
                "model": model,
                "detail": detail,
            },
            error_kwargs=extra,
        )

    gemini = RaiserField[[str, str]](
        RuntimeError,
        "Gemini ({model}) error: {detail}",
        test_input=("gemini-2.5-pro", "quota exhausted"),
        sst_error=GeminiError,
    )
    grok = RaiserField[[str, str]](
        RuntimeError,
        "Grok ({model}) error: {detail}",
        test_input=("grok-4", "upstream 503"),
        sst_error=GrokError,
    )
    dummi = RaiserField[[str]](
        Exception,
        "Dummi tripped over its own shoelaces: {detail}",
        test_input=("simulated failure #42",),
        sst_error=DummiError,
    )
