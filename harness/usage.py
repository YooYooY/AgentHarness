from collections import defaultdict
from dataclasses import dataclass, field
from utils import log


@dataclass
class TokenTracker:
    request_count: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    by_kind: dict = field(default_factory=lambda: defaultdict(int))

    def record(self, response, kind: str):
        usage = getattr(response, "usage", None)
        if usage is None:
            return

        prompt = getattr(usage, "prompt_tokens", 0) or 0
        completion = getattr(usage, "completion_tokens", 0) or 0
        total = getattr(usage, "total_tokens", 0) or 0

        self.request_count += 1
        self.prompt_tokens += prompt
        self.completion_tokens += completion
        self.total_tokens += total
        self.by_kind[kind] += total

        log.info(
            f"[Token] kind={kind}" f" input={prompt} output={completion} total={total}"
        )

    def summary(self):
        return (
            f"[Token Summary]\nrequests={self.request_count}\n"
            f"input={self.prompt_tokens}\n"
            f"output={self.completion_tokens}\n"
            f"total={self.total_tokens}\n"
            f"by_kind={dict(self.by_kind)}"
        )
