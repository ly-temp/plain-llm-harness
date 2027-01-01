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
    import json, os
    from datetime import datetime
    from urllib.request import Request, urlopen

    auth = os.environ["TOOL_calendar_API_KEY"]
    now = datetime.now().strftime("%Y%m%dT%H%M%S")
    req = Request(
        f"https://laiyuan-calendar-liard.vercel.app/getByDateTime?pw={auth}",
        data=f'{{"timeStart":"{now}"}}'.encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(req) as r:
        return json.loads(r.read().decode())

def trend_music(
    playlist_id: str = "4kJnc6VMs3de5BmCAX", territory: str = "HK"
) -> list[str]:
    import json, os, urllib.parse, urllib.request

    client_id, client_secret = os.environ["TOOL_trend_musics_API_KEY"].split(":", 1)

    auth_body = urllib.parse.urlencode(
        {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        }
    ).encode()
    auth_req = urllib.request.Request(
        "https://account.kkbox.com/oauth2/token",
        data=auth_body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(auth_req) as resp:
        token = json.loads(resp.read())["access_token"]

    query = urllib.parse.urlencode({"territory": territory, "limit": "50"})
    url = f"https://api.kkbox.com/v1.1/shared-playlists/{playlist_id}/tracks?{query}"
    tracks_req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {token}"}
    )
    with urllib.request.urlopen(tracks_req) as resp:
        data = json.loads(resp.read())["data"]

    return [f'{t["name"]} - {t["album"]["artist"]["name"]}' for t in data]

def trend_music(
    playlist_id:str="4kJnc6VMs3de5BmCAX", territory:str="HK"
) -> str:
    import json, os, urllib.parse, urllib.request

    client_id, client_secret = os.environ["TOOL_trend_musics_API_KEY"].split(":", 1)

    auth_body = urllib.parse.urlencode(
        {
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        }
    ).encode()
    auth_req = urllib.request.Request(
        "https://account.kkbox.com/oauth2/token",
        data=auth_body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    with urllib.request.urlopen(auth_req) as resp:
        token = json.loads(resp.read())["access_token"]

    query = urllib.parse.urlencode({"territory": territory, "limit": "50"})
    url = f"https://api.kkbox.com/v1.1/shared-playlists/{playlist_id}/tracks?{query}"
    tracks_req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {token}"}
    )
    with urllib.request.urlopen(tracks_req) as resp:
        data = json.loads(resp.read())["data"]

    return "\n".join(f'{t["name"]} - {t["album"]["artist"]["name"]}' for t in data)

def fetch(url: str) -> str:
    import time, curl_cffi

    time.sleep(1)
    r = curl_cffi.get(url, impersonate="chrome")
    return r.text

from tool_search import search

def news_local() -> str:
    import urllib.request

    with urllib.request.urlopen("https://rthk9.rthk.hk/rthk/news/rss/c_expressnews_clocal.xml") as resp:
        return resp.read().decode()

def weather() -> str:
    import urllib.request

    with urllib.request.urlopen("https://data.weather.gov.hk/weatherAPI/opendata/weather.php?dataType=fnd&lang=en") as resp:
        return resp.read().decode()


TOOLS: list[Tool] = [
    Tool(desc="now(): get current local date and time (ISO 8601)", fn=now),
    Tool(desc="update_customization(name:str=['IDENTITY.md','MEMORY.md','SOUL.md'],content:str,mode:str=['append','overwrite']): update a customization file; append adds content to the end, overwrite replaces the file. name must be IDENTITY.md (who you are: name, role, purpose, and fixed profile facts), SOUL.md (how you act: tone, communication style, priorities, and boundaries), or MEMORY.md (what you remember: user preferences, facts, and ongoing context across chats). Keep MEMORY.md up to date and prune outdated details.",  fn=update_customization),
    Tool(desc="send_message(title:str,body:str): send email to user", fn=send_message),
    Tool(desc="diary(method:str=['list','get'],fname:str,mode:str=['append','overwrite']): list laiyuan's diary, or get specific diary with file name from list. Should list before get", fn=diary),
    Tool(desc="stock(who:str=['laiyuan','father','mother']): get stock profit", fn=stock),
    Tool(desc="gps(who:str=['laiyuan','father','mother']): get gps location", fn=gps),
    Tool(desc="calendar(): get laiyuan's calendar", fn=calendar),
    Tool(desc="trend_music(): get trending music", fn=trend_music),
    Tool(desc="fetch(url:str): fetch a webpage", fn=fetch),
    Tool(desc="search(query:str): use search engine", fn=search),
    Tool(desc="news_local(): get local news", fn=news_local),
    Tool(desc="weather(): get weather forecast", fn=weather),
]

TOOL_MAP: dict[str, Tool] = {tool.name: tool for tool in TOOLS}

if __name__ == "__main__":
    #print(calendar())
    print(search('AI latest model',start=4))
