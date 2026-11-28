#!/usr/bin/env python3
"""Pollinations(무료, 키 없음) 이미지 생성 → samples/에 저장.
한 바퀴에 이미지마다 1회씩 시도하고 6초 쉬며 반복(무료 한도가 빡빡해서 재시도가 필요)."""
import json, os, time, urllib.parse, urllib.request

OUT = os.path.dirname(os.path.abspath(__file__))
JOBS = json.load(open(os.path.join(OUT, "jobs.json"), encoding="utf-8"))
DEADLINE = time.time() + float(os.environ.get("BUDGET", "280"))

def ok(name):
    p = os.path.join(OUT, name)
    return os.path.exists(p) and os.path.getsize(p) > 20000

def attempt(job):
    name = job["file"]
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(job["prompt"], safe="")
           + f"?width={job['w']}&height={job['h']}&nologo=true&seed={job['seed']}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
            ct = r.headers.get("content-type", "")
            status = r.status
        if status == 200 and len(data) > 20000 and ct.startswith("image"):
            open(os.path.join(OUT, name), "wb").write(data)
            print(f"OK {name} {len(data)//1024}KB", flush=True)
            return True
        print(f"-- {name} http={status} ct={ct} len={len(data)}", flush=True)
    except Exception as e:
        print(f"-- {name} err={type(e).__name__} {e}", flush=True)
    return False

rounds = 0
while time.time() < DEADLINE:
    pending = [j for j in JOBS if not ok(j["file"])]
    if not pending:
        break
    rounds += 1
    for j in pending:
        if time.time() >= DEADLINE:
            break
        attempt(j)
        time.sleep(5)
print(f"rounds={rounds} done={sum(1 for j in JOBS if ok(j['file']))}/{len(JOBS)}")
