import os, requests, time
from collections import Counter
from datetime import datetime, timezone, timedelta

QIITA_API = "https://qiita.com/api/v2"
ACCESS_TOKEN = os.environ["QIITA_ACCESS_TOKEN"]
USER_ID = os.environ["QIITA_USER_ID"]
SLACK_WEBHOOK = os.environ["SLACK_WEBHOOK_URL"]
HEADERS = {"Authorization": f"Bearer {ACCESS_TOKEN}"}

def fetch_paginated(path, per_page=100, max_pages=10):
    items = []
    for p in range(1, max_pages+1):
        r = requests.get(f"{QIITA_API}{path}", headers=HEADERS, params={"per_page":per_page,"page":p})
        r.raise_for_status()
        data = r.json()
        items.extend(data)
        if len(data) < per_page: break
        time.sleep(0.2)
    return items

def get_stocked(): return fetch_paginated(f"/users/{USER_ID}/stocks")
def get_authored(): return fetch_paginated(f"/users/{USER_ID}/items")

def count_tags(items):
    c = Counter()
    for it in items:
        for t in it.get("tags", []): c[t["name"].lower()] += 1
    return c

def build_blocks(stock, authored, backlog, ts):
    # Slack Block Kit payload
    return {
      "blocks": [
        {"type":"header","text":{"type":"plain_text","text":"📊 Qiita ストック分析"}},
        {"type":"context","elements":[{"type":"mrkdwn","text":f"{ts} JST"}]},
        {"type":"section","text":{"type":"mrkdwn","text":"*Top 5 ストックタグ*"}},
        {"type":"section","text":{"type":"mrkdwn","text":"\n".join([f"{i+1}. {t}: {c}" for i,(t,c) in enumerate(stock.most_common(5))])}},
        {"type":"section","text":{"type":"mrkdwn","text":"*“後回し”候補 Top 5*"}},
        {"type":"section","text":{"type":"mrkdwn","text":"\n".join([f"{i+1}. {t}  スコア: {s} (stock:{stock[t]}, authored:{authored.get(t,0)})" for i,(t,s) in enumerate(backlog[:5])])}},
      ]
    }

def main():
    jst = timezone(timedelta(hours=9))
    ts = datetime.now(jst).strftime("%Y-%m-%d %H:%M")

    stocks, authored = get_stocked(), get_authored()
    sc, ac = count_tags(stocks), count_tags(authored)
    backlog = sorted({t: sc[t] - 2*ac.get(t,0) for t in sc}.items(), key=lambda kv: kv[1], reverse=True)

    payload = build_blocks(sc, ac, backlog, ts)
    r = requests.post(SLACK_WEBHOOK, json=payload); r.raise_for_status()

if __name__=="__main__": main()
