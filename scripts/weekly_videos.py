"""이번 주 영상(최대 3편)을 index.html 의 VIDEO_SETS 에 자동으로 추가한다.

규칙
- 주(월~일)마다 TED-Ed 와 BBC Learning English 를 번갈아 쓴다 (지난 묶음의 반대쪽).
- TED-Ed: 채널 업로드 / BBC: 6 Minute English · Real Easy English 재생목록을 합친 것.
- '새 영상'만 쓴다 = 그 채널에서 지금까지 쓴 영상 중 가장 늦게 올라온 것보다 뒤에 올라온 영상.
  새 영상이 3편 넘으면 최신 3편, 모자라면 있는 만큼만(1~2편) 넣는다. 예전 영상으로 채우지 않는다.
- 새 영상이 하나도 없으면 아무것도 넣지 않고 실패로 끝난다 (GitHub가 저장소 주인에게 메일).
- #shorts 는 뺀다. 올라온 순서(오래된 것 먼저)로 넣는다.
- 지금까지 쓴 영상과 영상 번호나 제목이 같으면 뺀다 (다시 올린 영상도 걸러짐).
- 그 주 묶음이 이미 있으면 아무것도 하지 않는다.

사용: python scripts/weekly_videos.py [--week YYYY-MM-DD] [--dry-run]
"""
import argparse
import datetime as dt
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')

FEEDS = {
    'TED': ['channel_id=UCsooa4yRKGN_zEE8iknghZA'],          # TED-Ed 채널
    'BBC': ['playlist_id=PLcetZ6gSk96-FECmH9l7Vlx5VDigvgZpt',  # BBC 6 Minute English 재생목록
            'playlist_id=PLcetZ6gSk96_IQnT7zKUjp7GtQeeGDI1a'], # BBC Real Easy English 재생목록
}
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
KST = dt.timezone(dt.timedelta(hours=9))


def fetch_feed(query):
    url = 'https://www.youtube.com/feeds/videos.xml?' + query
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as r:
                root = ET.fromstring(r.read())
            items = []
            for e in root.findall('a:entry', NS):
                items.append({
                    'vid': e.find('yt:videoId', NS).text,
                    'title': e.find('a:title', NS).text or '',
                    'published': e.find('a:published', NS).text,
                })
            return items
        except Exception as ex:  # 네트워크 일시 오류는 몇 번 다시 시도
            last = ex
            time.sleep(10 * (attempt + 1))
    raise SystemExit('유튜브 목록을 못 가져옴: %s' % last)


EMOJI = re.compile('[\U0001F000-\U0001FAFF☀-➿⌀-⏿⬀-⯿️‍]')


def clean_ted(t):
    # 'How to walk correctly - Allegra Pearl' → 'How to walk correctly'
    if ' - ' in t:
        head, tail = t.rsplit(' - ', 1)
        if '?' not in tail and len(tail.split()) <= 4:
            t = head
    return t.strip()


def clean_bbc(t):
    t = t.split(' | ')[0]
    t = t.replace('6 Minute English', '')
    t = EMOJI.sub('', t)
    t = re.sub(r'#\w+', '', t)
    return re.sub(r'\s+', ' ', t).strip(' :-')


def norm(t):
    # 제목 비교용: 소문자 + 글자·숫자만 (따옴표·이모지·띄어쓰기 차이 무시)
    return re.sub(r'[^0-9a-z]', '', t.lower())


def pick(kind, used, used_titles):
    items = [it for q in FEEDS[kind] for it in fetch_feed(q)]
    items.sort(key=lambda x: x['published'], reverse=True)
    # 지금까지 쓴 영상 중 가장 늦게 올라온 시각 — 이보다 뒤에 올라온 것만 '새 영상'
    cutoff = max((it['published'] for it in items if it['vid'] in used), default='')
    items = [it for it in items if it['published'] > cutoff]
    out, seen, titles = [], set(), set(used_titles)
    for it in items:  # 최신 순
        if it['vid'] in seen:
            continue
        seen.add(it['vid'])
        t = it['title']
        if it['vid'] in used or '#shorts' in t.lower():
            continue
        if kind == 'TED':
            out.append({'vid': it['vid'], 'title': clean_ted(t), 'by': 'TED-Ed', 'p': it['published']})
        else:
            if '6 Minute English' in t:
                by = 'BBC 6 Minute English'
            elif 'Real Easy English' in t:
                by = 'BBC Real Easy English'
            else:
                continue
            out.append({'vid': it['vid'], 'title': clean_bbc(t), 'by': by, 'p': it['published']})
        # 영상 번호가 달라도 제목이 같으면(다시 올린 영상 등) 중복으로 본다
        if norm(out[-1]['title']) in titles:
            out.pop()
            continue
        titles.add(norm(out[-1]['title']))
        if len(out) == 3:
            break
    if not out:
        raise SystemExit('%s 에 새 영상이 없음 (마지막으로 쓴 영상 이후 업로드 없음)' % kind)
    return sorted(out, key=lambda x: x['p'])


def js(s):
    return s.replace('\\', '\\\\').replace("'", '’')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--week', help='그 주 월요일 (기본: 한국 시간 기준 이번 주 월요일)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    if a.week:
        monday = dt.date.fromisoformat(a.week)
    else:
        today = dt.datetime.now(KST).date()
        monday = today - dt.timedelta(days=today.weekday())
    week = monday.isoformat()

    html = open(INDEX, encoding='utf-8').read()
    m = re.search(r'var VIDEO_SETS = \[\n(.*?)\n\];', html, re.S)
    if not m:
        raise SystemExit('index.html 에서 VIDEO_SETS 를 못 찾음')
    block = m.group(1)
    weeks = re.findall(r"from:'(\d{4}-\d{2}-\d{2})'", block)
    if week in weeks:
        print('이미 %s 주 영상이 있음 — 할 일 없음' % week)
        return
    used = set(re.findall(r"vid:'([^']+)'", block))
    used_titles = {norm(t) for t in re.findall(r"title:'([^']*)'", block)}
    last_by = re.findall(r"by:'([^']+)'", block)[-1]
    kind = 'BBC' if 'TED' in last_by else 'TED'

    vids = pick(kind, used, used_titles)
    lines = ',\n'.join("    {vid:'%s', title:'%s', by:'%s'}" % (v['vid'], js(v['title']), v['by']) for v in vids)
    new_block = block + ",\n  {from:'%s', list:[\n%s\n  ]}" % (week, lines)
    html = html[:m.start(1)] + new_block + html[m.end(1):]

    label = 'TED-Ed' if kind == 'TED' else 'BBC Learning English'
    msg = '이번 주 영상: %s %d편 (%d/%d 주)' % (label, len(vids), monday.month, monday.day)
    print(msg)
    for v in vids:
        print('  %s  %s  (%s)' % (v['vid'], v['title'], v['by']))
    if a.dry_run:
        return
    open(INDEX, 'w', encoding='utf-8', newline='\n').write(html)
    out = os.environ.get('GITHUB_OUTPUT')
    if out:
        with open(out, 'a', encoding='utf-8') as f:
            f.write('msg=%s\n' % msg)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    main()
