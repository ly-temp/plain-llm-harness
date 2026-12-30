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


def add(x:int, y:int) -> str:
    return str(x + y)

def cmd(command: str) -> str:
    import subprocess
    from pathlib import Path

    ws = Path("./data/workspace").resolve()
    ws.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        ["/bin/sh", "-c", command],
        cwd=ws,
        capture_output=True,
        text=True,
    )
    return f"stdout:\n{res.stdout}\nstderr:\n{res.stderr}"

def now() -> str:
    from datetime import datetime, timedelta, timezone

    return datetime.now(timezone(timedelta(hours=+8))).isoformat(timespec="seconds")

def cmd(command: str) -> str:
    import subprocess
    from pathlib import Path

    WORKSPACE = "./data/workspace"
    ws = Path(WORKSPACE).resolve()
    ws.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [
            "bwrap",
            "--ro-bind", "/usr", "/usr",
            "--ro-bind-try", "/bin", "/bin",
            "--ro-bind-try", "/lib", "/lib",
            "--ro-bind-try", "/lib64", "/lib64",
            "--tmpfs", "/tmp",
            "--dev", "/dev",
            "--unshare-net",
            "--die-with-parent",
            "--setenv", "PATH", "/usr/local/bin:/usr/bin:/bin",
            "--bind", str(ws), "/workspace",
            "--chdir", "/workspace",
            "--",
            "/bin/sh", "-c", command,
        ],
        capture_output=True,
        text=True,
    )
    out = []
    if res.stdout:
        out.append("stdout:\n" + res.stdout)
    if res.stderr:
        out.append("stderr:\n" + res.stderr)
    return "\n".join(out)

def send_message(title:str="", body:str="") -> str:
    import os
    from urllib.parse import urlencode
    from urllib.request import Request, urlopen

    auth = os.environ["TOOL_send_message_API_KEY"]
    data = urlencode({"method": "mail", "receiver": "me", "title": title, "body": body}).encode()
    req = Request(
        "https://chat.laiyuantemp.workers.dev/send",
        data=data,
        headers={"authorization": auth, "User-Agent": "curl/8.0"},
    )
    with urlopen(req) as r:
        return r.read().decode()

def update_customization(name:str, content:str, mode:str) -> str:
    if name not in CUSTOMIZATION_FILES:
        raise ValueError(f"Unknown customization file: {name}")

    if mode == "append":
        updated_content = CUSTOMIZATION[name] + content
    elif mode == "overwrite":
        updated_content = content
    else:
        raise ValueError(f"Unknown mode: {mode}")

    CUSTOMIZATION_FILES[name].write_text(updated_content)
    CUSTOMIZATION[name] = updated_content
    return f"Updated {name}"

def diary(method:str, fname:str=None) -> str:
    from urllib.request import urlopen
    U="https://raw.githubusercontent.com/ly-blog/diary/refs/heads/main/"
    if method=="get":
        if not fname:
            return 'Must entery fname'
        with urlopen(U+"content/"+fname) as r:
            return r.read().decode()
    else:
        with urlopen(U+"index.txt") as r:
            return r.read().decode()

def stock(who:str) -> str:
    from urllib.request import urlopen

    MAP={'laiyuan':'ly','father':'fa','mother':'mm'}
    who=MAP[who]

    with urlopen(f"https://raw.githubusercontent.com/ly-temp/stock_profit/refs/heads/main/record/{who}/summary.md") as r:
        return r.read().decode()


TOOLS: list[Tool] = [
    Tool(desc="add(x:int,y:int): add two numbers", fn=add),
    Tool(desc="now(): get current local date and time (ISO 8601)", fn=now),
<<<<<<< HEAD
    Tool(desc="cmd(command:str): run unix command", fn=cmd),
=======
    Tool(desc="cmd(command:str): run command in unix shell", fn=cmd),
>>>>>>> 25238e5 (1)
    Tool(desc="update_customization(name:str=['IDENTITY.md','MEMORY.md','SOUL.md'],content:str,mode:str=['append','overwrite']): update a customization file; append adds content to the end, overwrite replaces the file. name must be IDENTITY.md (who you are: name, role, purpose, and fixed profile facts), SOUL.md (how you act: tone, communication style, priorities, and boundaries), or MEMORY.md (what you remember: user preferences, facts, and ongoing context across chats). Keep MEMORY.md up to date and prune outdated details.",  fn=update_customization),
    Tool(desc="send_message(title:str,body:str): send email to user", fn=send_message),
    Tool(desc="diary(method:str=['list','get'],fname:str,mode:str=['append','overwrite']): list laiyuan's diary, or get specific diary with file name from list. Should list before get", fn=diary),
    Tool(desc="stock(who:str=['laiyuan','father','mother']): get stock profit", fn=stock),
]

TOOL_MAP: dict[str, Tool] = {tool.name: tool for tool in TOOLS}

if __name__ == "__main__":
    print(cmd("pwd"))
    #print(send_message(title="test",body="test from python"))
