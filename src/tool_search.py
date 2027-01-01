class searchResult:
    def __init__(self, results: list[dict]):
        keys = {"url", "title", "content"}
        for r in results:
            if not keys.issubset(r):
                raise KeyError(f"missing keys: {keys - r.keys()}")
        self.results = results
    def __iter__(self):
        return iter(self.results)
    def __str__(self) -> str:
        import json
        return json.dumps(self.results)
    def __getitem__(self, index):
        return self.results[index]

def _search_brave(query: str) -> searchResult:
    import json, os, urllib.parse, urllib.request

    auth = os.environ["TOOL__search_brave_API_KEY"]
    req = urllib.request.Request(
        "https://api.search.brave.com/res/v1/web/search?q=" + urllib.parse.quote(query),
        headers={"X-Subscription-Token": auth},
    )
    data = json.loads(urllib.request.urlopen(req).read().decode())
    items = data.get("web", {}).get("results", []) + data.get("videos", {}).get("results", [])
    return searchResult([
        {
            "url": r.get("url"),
            "title": r.get("title"),
            "content": "\n".join(filter(None, [r.get("description"), *(r.get("extra_snippets") or [])])),
        }
        for r in items
    ])

def _search_exa(query: str) -> searchResult:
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
                    s = json.loads("\n".join(data))["source"]
                    sources.append({"url": s.get("url"), "title": s.get("title"), "content": ""})
                ev, data = "", []
            elif line.startswith("event: "):
                ev = line[7:]
            elif line.startswith("data: "):
                data.append(line[6:])
    return searchResult(sources)

def _search_tavily(query:str) -> searchResult:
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
    return searchResult([
        {k: r.get(k) for k in ("url", "title", "content")}
        for r in data.get("results", [])
    ])

def _search_tinyfish(query: str) -> searchResult:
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
    return searchResult([
        {"url": r.get("url"), "title": r.get("title"), "content": r.get("snippet")}
        for r in data.get("results", [])
    ])

def _search_firecrawl(query: str) -> searchResult:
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
    return searchResult([
        {"url": r.get("url"), "title": r.get("title"), "content": r.get("description")}
        for r in data.get("data", {}).get("web", [])
    ])

def _search(query:str, start:int=0) -> str:
    fn = [_search_brave,_search_exa,_search_tavily,_search_tinyfish,_search_firecrawl]
    #fn return: array of {"url","title","content"}

    fn = fn[start:]
    errs = []
    for f in fn:
        try:
            return f(query)
        except Exception as e:
            errs.append(f"{f.__name__}: {e}")
    return "\n".join(errs)

def search(query:str, start:int=0) -> str:
    from tool import fetch
    import html2text

    results = _search(query, start=start)
    blocks = []
    for r in results[:6]:
        try:
            fetched = html2text.html2text(fetch(r["url"]))
        except Exception as e:
            fetched = str(e)
        blocks.append(f'{r["url"]}\n{r["title"]}\n{r["content"]}\n{fetched}')
    return "\n---\n".join(blocks)

if __name__ == "__main__":
    print(search('AI latest model',start=4))
