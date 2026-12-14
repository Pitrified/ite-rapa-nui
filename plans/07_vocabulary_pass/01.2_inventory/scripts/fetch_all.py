"""Fetch both Wiktionary categories and the page wikitext. Logs every request."""
import os
import json, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

INV = Path(os.environ["ITE_INVENTORY_DIR"])
RAW = INV / "raw"
LOG = INV / "requests.log"
UA = "ite-rapa-nui-survey/0.1 (language learning research)"
last = {}
count = 0


def get(site, params, out):
    global count
    gap = time.time() - last.get(site, 0)
    if gap < 11:
        time.sleep(11 - gap)
    url = f"https://{site}.wiktionary.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    t = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            status, body = r.status, r.read()
    except urllib.error.HTTPError as e:
        status, body = e.code, b""
    last[site] = time.time()
    count += 1
    with LOG.open("a") as f:
        f.write(f"{t}\tGET\t{status}\t{len(body)} bytes\t{url}\n")
    if not body:
        raise SystemExit(f"request failed {status} {url}")
    (RAW / out).write_bytes(body)
    return json.loads(body)


def members(site, cat, prefix):
    titles, cont, i = [], {}, 0
    while True:
        p = {"action": "query", "list": "categorymembers", "cmtitle": cat,
             "cmlimit": "500", "cmnamespace": "0", "format": "json", **cont}
        d = get(site, p, f"{prefix}_cat_{i}.json")
        titles += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" in d:
            cont = d["continue"]; i += 1
        else:
            return titles


def pages(site, titles, prefix):
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        p = {"action": "query", "prop": "revisions", "rvprop": "content",
             "rvslots": "main", "format": "json", "titles": "|".join(chunk)}
        get(site, p, f"{prefix}_pages_{i // 50:02d}.json")


en = members("en", "Category:Rapa_Nui_lemmas", "en")
es = members("es", "Categoría:RAP:Lemas", "es")
(INV / "en_members.json").write_text(json.dumps(en, ensure_ascii=False, indent=0))
(INV / "es_members.json").write_text(json.dumps(es, ensure_ascii=False, indent=0))
print(len(en), len(es), flush=True)
# interleave: sites spaced independently, so run en then es sequentially is fine
pages("en", en, "en")
pages("es", es, "es")
print("requests", count)
