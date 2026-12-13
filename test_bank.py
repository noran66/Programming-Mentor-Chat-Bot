"""Sanity checks: python test_bank.py  (reference solutions pass, known-bad code is caught, problems switch correctly)."""
import warnings; warnings.filterwarnings("ignore")
from fastapi.testclient import TestClient
from app import app, BANK, ORDER
c = TestClient(app)
BAD = {  # (problem, wrong code) -> must FAIL at least one test and trigger the matching review hint
 "P01": BANK["P01"]["starter"],
 "P02": "def count_vowels(s):\n    return sum(1 for ch in s if ch in 'aeiou')",
 "P03": "def is_palindrome(s):\n    return s == s[::-1]",
 "P04": "def two_sum(nums, target):\n    for i in range(len(nums)):\n        for j in range(i + 1, len(nums)):\n            if nums[i] + nums[j] == target:\n                return [i, j]",
 "P05": "def is_valid(s):\n    return s.count('(') == s.count(')') and s.count('[') == s.count(']') and s.count('{') == s.count('}')",
 "P06": "def merge_intervals(intervals):\n    out = []\n    for s, e in intervals:\n        if out and s <= out[-1][1]:\n            out[-1][1] = max(out[-1][1], e)\n        else:\n            out.append([s, e])\n    return out",
 "P07": "def longest_unique(s):\n    best = 0\n    for i in range(len(s)):\n        seen = set()\n        for ch in s[i:]:\n            if ch in seen: break\n            seen.add(ch)\n        best = max(best, len(seen))\n    return best",
 "P08": "def coin_change(coins, amount):\n    n = 0\n    for c in sorted(coins, reverse=True):\n        n += amount // c\n        amount %= c\n    return n if amount == 0 else -1",
 "P09": "def trap(height):\n    t = 0\n    for i in range(len(height)):\n        t += max(0, min(max(height[:i+1]), max(height[i:])) - height[i])\n    return t",
}
BAD |= {
 "P13": "def second_largest(nums):\n    return sorted(nums)[-2] if len(nums) > 1 else -1",
 "P16": "def unique(nums):\n    return list(set(nums))",
 "P18": "def max_subarray(nums):\n    best = cur = 0\n    for x in nums:\n        cur = max(0, cur + x)\n        best = max(best, cur)\n    return best",
 "P22": "def rotate(nums, k):\n    return nums[-k:] + nums[:-k]",
 "P20": "def climb_stairs(n):\n    return n if n < 3 else climb_stairs(n - 1) + climb_stairs(n - 2)",
 "P23": "def count_primes(n):\n    return sum(all(i % j for j in range(2, i)) for i in range(2, n))",
 "P30": "def word_break(s, words):\n    if not s: return True\n    return any(s.startswith(w) and word_break(s[len(w):], words) for w in words)",
}
for pid in ORDER:
    sid = c.post("/api/select", json={"id": pid}).json()["session"]
    ok = c.post("/api/run", json={"session": sid, "code": BANK[pid]["sol"]}).json()["run"]
    assert ok["passed"] == ok["total"], (pid, ok["status"], ok["error"])
    if pid not in BAD: print(pid, BANK[pid]["level"].ljust(6), f"ref {ok['passed']}/{ok['total']}"); continue
    bad = c.post("/api/run", json={"session": sid, "code": BAD[pid]}).json()["run"]
    rv = c.post("/api/chat", json={"session": sid, "message": "Review my code", "code": BAD[pid], "mode": "review"}).json()
    print(pid, BANK[pid]["level"].ljust(6), f"ref {ok['passed']}/{ok['total']}", "| bad:", bad["status"] if not bad["error"] else bad["error"], "| review:", rv["confidence"]["label"])
    assert bad["error"] or bad["passed"] < bad["total"], pid
assert len(ORDER) >= 30
# progress, switching, next problem
r = c.post("/api/chat", json={"session": sid, "message": "Next problem", "mode": "next"}).json(); print(r["message"], r.get("switch"))
print(c.get("/api/progress", params={"session": sid}).json()["items"][0]["value"])
print("ALL OK")
