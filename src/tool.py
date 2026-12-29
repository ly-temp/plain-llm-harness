from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

CUSTOMIZATION_FILES = {
    name: Path(__file__).resolve().parents[1] / "data" / name
    for name in ("IDENTITY.md", "SOUL.md", "MEMORY.md")
}
CUSTOMIZATION = {
    name: path.read_text() for name, path in CUSTOMIZATION_FILES.items()
}


@dataclass
class Tool:
    desc: str
    fn: Callable[..., str]
    name: str = field(init=False)

    def __post_init__(self) -> None:
        self.name = self.fn.__name__


def add(x: int, y: int) -> str:
    return str(x + y)

def now() -> str:
    from datetime import datetime

    return datetime.now().astimezone().isoformat(timespec="seconds")

def send_message(title="", body="") -> str:
    import os
    from urllib.parse import urlencode
    from urllib.request import Request, urlopen

    auth = os.environ["TOOL_send_message_API_KEY"]
    data = urlencode({"method": "mail", "receiver": "me", "title": title, "body": body}).encode()
    req = Request("https://chat.laiyuantemp.workers.dev/send", data=data, headers={"authorization": auth})
    with urlopen(req, timeout=15) as r:
        return r.read().decode()

def update_customization(name: str, content: str) -> str:
    if name not in CUSTOMIZATION_FILES:
        raise ValueError(f"Unknown customization file: {name}")
    CUSTOMIZATION_FILES[name].write_text(content)
    CUSTOMIZATION[name] = content
    return f"Updated {name}"

def list_diary() -> str:
    from urllib.request import urlopen

TOOLS: list[Tool] = [
    Tool(desc="add two numbers: add(x, y)", fn=add),
    Tool(desc="get current local date and time (ISO 8601)", fn=now),
    Tool(
        desc="replace a customization file: update_customization(name, content); name must be IDENTITY.md (Defines the surface-level traits, role, and basic profile of the assistant.), SOUL.md (Governs the internal personality, communication style, and behavioral boundaries.), or MEMORY.md (Stores persistent user details and ongoing context across separate conversations.) You should regular update your memory, and forgive things.",
        fn=update_customization,
    ),
    Tool(desc="send email to user", fn=send_message)
]

TOOL_MAP: dict[str, Tool] = {tool.name: tool for tool in TOOLS}