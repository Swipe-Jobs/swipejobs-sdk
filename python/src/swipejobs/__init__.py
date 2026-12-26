"""Official zero-dependency Python SDK for SwipeJobs Public API (https://swipejobs.ru)."""
from .client import DEFAULT_BASE_URL, RateLimitError, SwipeJobsAPIError, SwipeJobsClient

__all__ = [
    "DEFAULT_BASE_URL",
    "SwipeJobsClient",
    "SwipeJobsAPIError",
    "RateLimitError",
]
__version__ = "0.1.1"
