"""Simple load test for NF2: N concurrent logged-in users, each sending M requests.

Usage:
    python scripts/load_test.py --base https://<FQDN> --email demo@ankommen.example --password <pw>
Only the Python standard library is needed.
"""

import argparse
import http.cookiejar
import re
import statistics
import threading
import time
import urllib.parse
import urllib.request

PATHS = ["/roadmap/", "/roadmap/dashboard/", "/steps/anmeldung/", "/steps/"]


def login(base, email, password):
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    html = opener.open(base + "/accounts/login/").read().decode()
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html).group(1)
    data = urllib.parse.urlencode({"csrfmiddlewaretoken": token, "username": email, "password": password}).encode()
    url = base + "/accounts/login/"
    request = urllib.request.Request(url, data=data, headers={"Referer": url})
    opener.open(request).read()
    return opener


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="http://localhost")
    parser.add_argument("--email", default="demo@ankommen.example")
    parser.add_argument("--password", required=True)
    parser.add_argument("--users", type=int, default=20)
    parser.add_argument("--requests", type=int, default=50)
    args = parser.parse_args()

    times, errors, lock = [], [0], threading.Lock()

    def user():
        opener = login(args.base, args.email, args.password)
        for i in range(args.requests):
            start = time.perf_counter()
            try:
                response = opener.open(args.base + PATHS[i % len(PATHS)])
                response.read()
                ok = response.status == 200
            except Exception:
                ok = False
            elapsed = (time.perf_counter() - start) * 1000
            with lock:
                times.append(elapsed)
                errors[0] += 0 if ok else 1

    threads = [threading.Thread(target=user) for _ in range(args.users)]
    begin = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    duration = time.perf_counter() - begin
    times.sort()
    p95 = times[int(len(times) * 0.95)]
    print(f"users={args.users} requests={len(times)} errors={errors[0]} throughput={len(times) / duration:.0f} req/s")
    print(f"median={statistics.median(times):.0f} ms  p95={p95:.0f} ms  max={times[-1]:.0f} ms")
    print("NF2 (p95 < 500 ms):", "PASS" if p95 < 500 else "FAIL")


if __name__ == "__main__":
    main()
