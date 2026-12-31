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

def now() -> str:
    from datetime import datetime, timedelta, timezone

    return datetime.now(timezone(timedelta(hours=+8))).isoformat(timespec="seconds")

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

def gps(who:str) -> str:
    import os
    from urllib.request import urlopen

    auth = os.environ["TOOL_gps_API_KEY"]

    MAP={'laiyuan':'laiyuan-samsung','father':'father-iphone','mother':'mother-nokia'}
    who=MAP[who]

    with urlopen(f"https://laiyuan-gps-http.vercel.app/get?pw={auth}&dev={who}&geo=1") as r:
        return r.read().decode()

def calendar() -> str:
    import os
    from urllib.request import urlopen

    auth = os.environ["TOOL_calendar_API_KEY"]

    with urlopen(f"https://laiyuan-calendar-liard.vercel.app/output?pw={auth}") as r:
        return r.read().decode()

def _search_brave(query:str) -> str:
    import json, os, urllib.parse, urllib.request

    auth = os.environ["TOOL__search_brave_API_KEY"]
    req = urllib.request.Request(
        "https://api.search.brave.com/res/v1/web/search?q=" + urllib.parse.quote(query),
        headers={"X-Subscription-Token": auth},
    )
    data = json.loads(urllib.request.urlopen(req).read().decode())
    items = data.get("web", {}).get("results", []) + data.get("videos", {}).get("results", [])
    return json.dumps([
        {k: r.get(k) for k in ("title", "url", "description", "extra_snippets")}
        for r in items
    ])

def _search_exa(query:str) -> str:
    import json, os, urllib.request

    key = os.environ["TOOL__search_exa_API_KEY"]
    body = json.dumps({
        "query": query,
        "outputSchema": {"type": "object"},
    }).encode()
    req = urllib.request.Request(
        "https://api.exa.ai/agent/runs",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "x-api-key": key,
        },
    )
    sources = []
    ev, data = "", []
    with urllib.request.urlopen(req) as resp:
        for line in resp.read().decode().splitlines() + [""]:
            if not line:
                if ev == "agent_run.source.added" and data:
                    sources.append(json.loads("\n".join(data))["source"])
                ev, data = "", []
            elif line.startswith("event: "):
                ev = line[7:]
            elif line.startswith("data: "):
                data.append(line[6:])
    return json.dumps(sources)

def _search_tavily(query:str) -> str:
    import json, os, urllib.request

    key = os.environ["TOOL__search_tavily_API_KEY"]
    body = json.dumps({
        "query": query,
        "search_depth": "advanced",
        "include_favicon": True,
        "include_usage": True,
    }).encode()
    req = urllib.request.Request(
        "https://api.tavily.com/search",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
    return json.dumps([
        {k: r.get(k) for k in ("url", "title", "content")}
        for r in data.get("results", [])
    ])

def _search_tinyfish(query:str) -> str:
    import json, os, urllib.parse, urllib.request

    key = os.environ["TOOL__search_tinyfish_API_KEY"]
    params = urllib.parse.urlencode({
        "query": query,
        "location": "US",
        "language": "en",
    })
    req = urllib.request.Request(
        f"https://api.search.tinyfish.ai?{params}",
        headers={
            "X-API-Key": key,
            "X-TF-Request-Origin": "api",
            "X-TF-API-Source": "onboarding",
            "X-TF-API-Example": "curl-search",
            "X-TF-Connect-Source": "setup_page",
            "X-TF-Connect-Client": "curl",
            "X-TF-Connect-Attempt-Id": "ee835260-0e57-4c80-8e88-7c4ea677b079",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
    return json.dumps([
        {k: r.get(k) for k in ("snippet", "title", "url")}
        for r in data.get("results", [])
    ])

def _search_firecrawl(query:str) -> str:
    import json, os, urllib.request

    key = os.environ["TOOL__search_firecrawl_API_KEY"]
    body = json.dumps({
        "query": query,
        "limit": 5,
    }).encode()
    req = urllib.request.Request(
        "https://api.firecrawl.dev/v2/search",
        data=body,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
    return json.dumps([
        {k: r.get(k) for k in ("url", "title", "description")}
        for r in data.get("data", {}).get("web", [])
    ])

def search(query:str, start=0) -> str:
    fn = [_search_brave,_search_exa,_search_tavily,_search_tinyfish,_search_firecrawl]

    fn = fn[start:]
    errs = []
    for f in fn:
        try:
            return f(query)
        except Exception as e:
            errs.append(f"{f.__name__}: {e}")
    return "\n".join(errs)



TOOLS: list[Tool] = [
    Tool(desc="add(x:int,y:int): add two numbers", fn=add),
    Tool(desc="now(): get current local date and time (ISO 8601)", fn=now),
    Tool(desc="update_customization(name:str=['IDENTITY.md','MEMORY.md','SOUL.md'],content:str,mode:str=['append','overwrite']): update a customization file; append adds content to the end, overwrite replaces the file. name must be IDENTITY.md (who you are: name, role, purpose, and fixed profile facts), SOUL.md (how you act: tone, communication style, priorities, and boundaries), or MEMORY.md (what you remember: user preferences, facts, and ongoing context across chats). Keep MEMORY.md up to date and prune outdated details.",  fn=update_customization),
    Tool(desc="send_message(title:str,body:str): send email to user", fn=send_message),
    Tool(desc="diary(method:str=['list','get'],fname:str,mode:str=['append','overwrite']): list laiyuan's diary, or get specific diary with file name from list. Should list before get", fn=diary),
    Tool(desc="stock(who:str=['laiyuan','father','mother']): get stock profit", fn=stock),
    Tool(desc="gps(who:str=['laiyuan','father','mother']): get gps location", fn=gps),
    Tool(desc="calendar(): get laiyuan's calendar", fn=calendar),
    Tool(desc="search(query:str): use search engine", fn=search),
]

TOOL_MAP: dict[str, Tool] = {tool.name: tool for tool in TOOLS}

if __name__ == "__main__":
    print(search('AI trend',start=4))
