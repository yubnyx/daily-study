"""보안 뉴스의 제목과 링크만 모아 news.json 을 만든다. 본문은 가져오지 않는다.

    python3 news.py          # news.json 쓰기
    python3 news.py --check  # 네트워크 없이 자체 점검
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit

KST = dt.timezone(dt.timedelta(hours=9))
OUT = pathlib.Path(__file__).parent / "news.json"
MAX_BYTES = 5_000_000
KEV = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
TOPIC = re.compile(
    r"취약점|악성|랜섬|해킹|해커|침해|유출|피싱|공격|제로데이|CVE-|vulnerab|exploit|ransom|breach|zero-day"
    r"|malware|phish|hack|attack|flaw|\bRCE\b|backdoor|patch|inject", re.I)
# 묶음, 출처, 주소, 개수, 며칠 안의 글, 제목 거르기
FEEDS = [
    ("국내", "보호나라", "https://www.boho.or.kr/kr/rss.do?bbsId=B0000133", 2, 14, False),
    ("국내", "데일리시큐", "https://www.dailysecu.com/rss/allArticle.xml", 4, 4, True),
    ("해외", "The Hacker News", "https://feeds.feedburner.com/TheHackersNews", 3, 4, True),
    ("해외", "Dark Reading", "https://www.darkreading.com/rss.xml", 2, 4, True),
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (daily-study)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        body = r.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("response too large")
    return body


def parse_date(text):
    text = (text or "").strip()
    try:
        d = parsedate_to_datetime(text)
    except (TypeError, ValueError, IndexError):
        try:
            d = dt.datetime.fromisoformat(text)
        except ValueError:
            return None
    return (d if d.tzinfo else d.replace(tzinfo=KST)).astimezone(KST)


def parse_feed(body, group, source, count, days, only_topic, now):
    """피드는 믿을 수 없는 입력이다: DTD 금지, https 링크만. 글자 이스케이프는 화면에서 한다."""
    if b"<!DOCTYPE" in body.upper() or b"<!ENTITY" in body.upper():
        raise ValueError("feed contains a DTD")
    found = {}
    for it in ET.fromstring(body.strip()).iter("item"):
        title = html.unescape(" ".join((it.findtext("title") or "").split()))[:200]
        link = (it.findtext("link") or "").strip()
        date = parse_date(it.findtext("pubDate"))
        if (title and date and urlsplit(link).scheme == "https" and now - date <= dt.timedelta(days=days)
                and (not only_topic or TOPIC.search(title))):
            found[link] = (date, {"g": group, "s": source, "t": title, "u": link, "d": date.date().isoformat()})
    return [x for _, x in sorted(found.values(), key=lambda p: p[0], reverse=True)[:count]]


def parse_kev(body, count=2):
    out = []
    for v in sorted(json.loads(body)["vulnerabilities"], key=lambda v: v["dateAdded"], reverse=True)[:count]:
        if not re.fullmatch(r"CVE-\d{4}-\d{4,}", v["cveID"]):
            raise ValueError("unexpected CVE id")
        name = " ".join(dict.fromkeys(f"{v['vendorProject']} {v['product']}".split()))
        out.append({"g": "실제 공격에 쓰인 취약점", "s": "CISA", "t": f"{name} ({v['cveID']})"[:200],
                    "u": f"https://nvd.nist.gov/vuln/detail/{v['cveID']}", "d": v["dateAdded"]})
    return out


def main():
    now, items = dt.datetime.now(KST), []
    jobs = [(u, lambda b, a=(g, s, n, d, f): parse_feed(b, *a, now), s) for g, s, u, n, d, f in FEEDS]
    for url, parse, name in jobs + [(KEV, parse_kev, "CISA")]:
        try:
            got = parse(fetch(url))
            items += got
            print(name, len(got))
        except Exception as e:  # 한 곳이 막혀도 나머지는 싣는다
            print(name, "실패:", type(e).__name__, e, file=sys.stderr)
    if not items:
        sys.exit("모은 뉴스가 없어 어제 것을 그대로 둔다")
    OUT.write_text(json.dumps({"at": now.isoformat(timespec="minutes"), "items": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def check():
    now = dt.datetime(2026, 12, 15, 12, tzinfo=KST)
    item = lambda t, u, d="Tue, 15 Dec 2026 01:00:00 +0000": f"<item><title>{t}</title><link>{u}</link><pubDate>{d}</pubDate></item>"
    body = ("<rss><channel>" + item("새 취약점 &amp;lt;b&amp;gt;", "https://a.kr/1") + item("취약점", "javascript:alert(1)") + item("취약점", "http://a.kr/2")
            + item("날씨", "https://a.kr/3") + item("해킹", "https://a.kr/4", "Tue, 01 Dec 2026 01:00:00 +0000") + "</channel></rss>").encode()
    assert [x["u"] for x in parse_feed(body, "국내", "x", 5, 4, True, now)] == ["https://a.kr/1"]
    try:
        parse_feed(b'<!DOCTYPE x [<!ENTITY a "b">]><rss/>', "g", "s", 1, 1, False, now)
    except ValueError:
        pass
    else:
        raise AssertionError("DTD")
    kev = lambda c: json.dumps({"vulnerabilities": [{"cveID": c, "dateAdded": "2026-12-14", "vendorProject": "A", "product": "A B"}]})
    assert parse_kev(kev("CVE-2026-12345"))[0]["t"] == "A B (CVE-2026-12345)"
    try:
        parse_kev(kev("../x"))
    except ValueError:
        pass
    else:
        raise AssertionError("CVE")
    print("점검 통과")


check() if "--check" in sys.argv else main()
