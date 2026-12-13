"""CodeBuddy problem bank. Add a problem = add one P(...) call. Tests are ([args...], expected); `big` tests get
their expected value from the reference solution, so slow (brute-force) code times out on them."""
import copy

BANK, ORDER = {}, []
w = lambda t: [([a], e) for a, e in t]  # single-argument tests


def P(id, title, level, topic, fn, sig, statement, inp, out, con, edge, concept, ex, tests, hints, sol, bugs=(), big=(), starter=None):
    BANK[id] = dict(id=id, title=title, level=level, topic=topic, fn=fn, why="Recommended because it practices " + topic,
        statement=statement, input=inp, output=out, constraints=con, concept=concept, examples=ex, tests=list(tests), hints=hints,
        sol=sol, bugs=list(bugs), big=list(big),
        analysis=f"Input: {inp}. Output: {out}. Constraints: {con}. Edge cases to think about: {edge}.",
        starter=starter or f"def {sig}:\n    # write your code here\n    pass")
    ORDER.append(id)


# ---------------- EASY ----------------
P("P01", "Maximum of a List", "Easy", "loops and edge cases", "find_max", "find_max(numbers)",
  "Given a list of integers, return the largest value.", "A list of integers numbers", "The largest integer", "1 ≤ n ≤ 1000",
  "a list with one number, and a list where every number is negative",
  "A 'running best' (linear scan): keep one variable with the best value so far and update it while you read each item once.",
  [([[3, 7, 2, 5]], 7), ([[-5, -2, -9]], -2)],
  w([([3, 7, 2, 5], 7), ([-5, -2, -9], -2), ([4], 4), ([0, 0], 0), ([-1], -1)]),
  [("What do you need to keep track of while you look at the numbers? Which value could be your starting maximum?",
    "Imagine one box called 'best'. What number should you put in the box before you start?"),
   ("Try starting with the first number in the list instead of a fixed number. Then compare each next number with it.",
    "Put the first number of the list in the box. Do not use 0, because the numbers can be negative."),
   ("Loop over the list. When a number is bigger than your current best, update the best.",
    "Look at each number. If it is bigger than the box, replace the box."),
   ("Pseudocode: best = first item; for each item: if item > best, best = item; return best.",
    "Steps: take the first number. Check the rest one by one. Keep the biggest. Give it back.")],
  "def find_max(numbers):\n    largest = numbers[0]\n    for number in numbers:\n        if number > largest:\n            largest = number\n    return largest",
  bugs=[dict(rx=r"^\s*(?:int\s+|long\s+|var\s+)?(largest|max|maximum|best|biggest|result|ans|answer|mx)\s*=\s*0\s*;?\s*$", tag="start value too high",
             msg="what if all the numbers are negative? Try [-5, -2, -9].",
             why="Your start value 0 is bigger than every number in a list of negatives, so the result can be 0.")],
  starter="def find_max(numbers):\n    largest = 0\n    for number in numbers:\n        if number > largest: largest = number\n    return largest")

P("P02", "Count Vowels", "Easy", "strings and case handling", "count_vowels", "count_vowels(s)",
  "Return how many vowels (a, e, i, o, u) the string contains. Upper and lower case both count.",
  "A string s", "An integer: the number of vowels", "0 ≤ len(s) ≤ 1000", "an empty string, capital letters, a word with no vowels",
  "Normalize first (e.g. lower case), then do one pass with a counter.",
  [(["Hello World"], 3), (["PYTHON"], 1)],
  w([("Hello World", 3), ("PYTHON", 1), ("AEIOU", 5), ("rhythm", 0), ("", 0), ("Programming Mentor", 5)]),
  [("What counts as a vowel here, and what could make 'A' and 'a' different for your check?", "List the vowel letters. Is 'A' the same as 'a' for the computer?"),
   ("Make every letter the same case before you check it.", "Turn the text into small letters first, then check each letter."),
   ("Loop over the characters and add 1 to a counter when the character is a vowel.", "Go letter by letter. If it is a vowel, add one to your counter."),
   ("Pseudocode: count = 0; for ch in s.lower(): if ch in 'aeiou': count += 1; return count.", "Steps: make letters small. Look at each letter. Count the vowels. Give the count back.")],
  "def count_vowels(s):\n    return sum(1 for ch in s.lower() if ch in 'aeiou')",
  bugs=[dict(rx=r"in\s*[\"']aeiou[\"']", unless=r"lower|upper|casefold|AEIOU", tag="case not handled",
             msg="what happens with capital letters such as 'AEIOU'?", why="Your check only knows lower-case vowels, so 'A' is not counted.")])

P("P03", "Valid Palindrome", "Easy", "two-pointer / string cleaning", "is_palindrome", "is_palindrome(s)",
  "Return True if the string reads the same forwards and backwards, ignoring case and any character that is not a letter or digit.",
  "A string s", "True or False", "0 ≤ len(s) ≤ 2000", "an empty string, spaces and punctuation, mixed case",
  "Clean the data first, then compare it with its reverse (or use two pointers moving inward).",
  [(["A man, a plan, a canal: Panama"], "true"), (["race a car"], "false")],
  w([("A man, a plan, a canal: Panama", True), ("race a car", False), ("", True), ("No 'x' in Nixon", True), ("ab", False), ("0P", False)]),
  [("Which characters should be ignored? Try the first example with commas and spaces.", "Look at 'A man, a plan'. Which characters are not letters or digits?"),
   ("Build a cleaned version of the text: keep only letters and digits, all in lower case.", "First make a new text with only letters and digits, in small letters."),
   ("A cleaned text is a palindrome if it reads the same forwards and backwards. How can you reverse it?", "Compare the clean text with the same text turned around."),
   ("Pseudocode: clean = [c.lower() for c in s if c.isalnum()]; return clean == reversed copy of clean.", "Steps: keep letters and digits. Make them small. Reverse a copy. Compare.")],
  "def is_palindrome(s):\n    clean = [c.lower() for c in s if c.isalnum()]\n    return clean == clean[::-1]",
  bugs=[dict(rx=r"==\s*\w+\[::-1\]", unless=r"isalnum|lower|isalpha|re\.", tag="input not cleaned",
             msg="what about spaces, commas and capital letters in 'A man, a plan, a canal: Panama'?", why="You compare the raw text, so punctuation and case break the match.")])

# ---------------- MEDIUM ----------------
P("P04", "Two Sum", "Medium", "hash maps", "two_sum", "two_sum(nums, target)",
  "Return the indices [i, j] (with i < j) of the two numbers that add up to target. Exactly one pair exists.",
  "A list of integers nums and an integer target", "A list [i, j] with i < j", "2 ≤ n ≤ 20000; exactly one valid pair",
  "negative numbers, equal numbers like [3, 3], and a large list (a slow solution will time out)",
  "A hash map (dictionary) lets you answer 'have I seen this number before?' in constant time, so one pass is enough.",
  [([[2, 7, 11, 15], 9], "[0, 1]"), ([[3, 2, 4], 6], "[1, 2]")],
  [([[2, 7, 11, 15], 9], [0, 1]), ([[3, 2, 4], 6], [1, 2]), ([[3, 3], 6], [0, 1]), ([[-1, -2, -3, -4], -6], [1, 3]), ([[1, 5, 8, 3], 11], [2, 3])],
  [("A pair of loops works, but what happens when the list has 20000 numbers? Is there a faster idea?", "Checking every pair is slow for big lists. Can you remember numbers you saw before?"),
   ("For each number x, which other number would complete the sum? How can you check quickly if you already saw it?", "For each number, the partner is target minus the number. Did you see the partner already?"),
   ("Use a dictionary that maps each seen number to its index, and look up target - x before storing x.", "Keep a notebook of numbers you saw and where. Ask the notebook for the partner."),
   ("Pseudocode: seen = {}; for i, x: if target-x in seen: return [seen[target-x], i]; seen[x] = i.", "Steps: for each number, ask if its partner is in the notebook. If yes, answer. If not, write it down.")],
  "def two_sum(nums, target):\n    seen = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return [seen[target - x], i]\n        seen[x] = i",
  big=[[list(range(20000)), 39997]])

P("P05", "Valid Parentheses", "Medium", "stacks", "is_valid", "is_valid(s)",
  "The string contains only ( ) [ ] { }. Return True if every bracket is closed by the same type, in the correct order.",
  "A string s of brackets", "True or False", "1 ≤ len(s) ≤ 10000", "a lone closing bracket, wrong order like '([)]', unclosed brackets like '(('",
  "A stack (last in, first out) matches the most recent opening bracket with the next closing bracket.",
  [(["()[]{}"], "true"), (["([)]"], "false")],
  w([("()", True), ("()[]{}", True), ("(]", False), ("([)]", False), ("{[]}", True), ("((", False), (")", False), ("(" * 5000 + ")" * 5000, True)]),
  [("Is counting the brackets enough? Think about '([)]'.", "Does '([)]' look correct to you? Why not?"),
   ("The last bracket you opened must be the first one you close. Which structure works like that?", "Think of a stack of plates: you take the top one first."),
   ("Push each opening bracket on a stack. For a closing bracket, the top of the stack must be its partner.", "Opening bracket: put it on the pile. Closing bracket: it must match the top of the pile."),
   ("Pseudocode: for ch: if opening, push; else if stack is empty or top doesn't match, return False; at the end return stack is empty.", "Steps: push openers. Match closers with the top. At the end the pile must be empty.")],
  "def is_valid(s):\n    pair = {')': '(', ']': '[', '}': '{'}\n    stack = []\n    for ch in s:\n        if ch in pair:\n            if not stack or stack.pop() != pair[ch]:\n                return False\n        else:\n            stack.append(ch)\n    return not stack",
  bugs=[dict(rx=r"\.count\(", unless=r"stack|append", tag="counting instead of matching",
             msg="counting brackets cannot see the order. What does your code say about '([)]'?", why="Equal counts do not prove that brackets are closed in the right order.")])

P("P06", "Merge Intervals", "Medium", "sorting and sweeping", "merge_intervals", "merge_intervals(intervals)",
  "Given a list of [start, end] intervals, merge all overlapping ones (touching ends count as overlap) and return the result sorted by start.",
  "A list of [start, end] pairs", "A list of merged [start, end] pairs sorted by start", "1 ≤ n ≤ 1000",
  "unsorted input like [[5,6],[1,3],[2,4]], touching intervals like [1,4] and [4,5], one interval inside another",
  "Sort by start, then sweep once: either extend the last merged interval or start a new one. Total cost is dominated by the sort, O(n log n).",
  [([[[1, 3], [2, 6], [8, 10], [15, 18]]], "[[1, 6], [8, 10], [15, 18]]"), ([[[1, 4], [4, 5]]], "[[1, 5]]")],
  w([([[1, 3], [2, 6], [8, 10], [15, 18]], [[1, 6], [8, 10], [15, 18]]), ([[1, 4], [4, 5]], [[1, 5]]), ([[5, 6], [1, 3], [2, 4]], [[1, 4], [5, 6]]),
     ([[1, 10], [2, 3]], [[1, 10]]), ([[1, 2]], [[1, 2]])]),
  [("Would it be easier if the intervals came in a clear order? Which order?", "Try [[5,6],[1,3],[2,4]]. What would you do first to make it easier?"),
   ("Sort the intervals by their start value, then walk through them once.", "Put the intervals in order from the smallest start."),
   ("Keep a result list. If the next interval starts before the last result ends, extend that end; otherwise add a new interval.", "Compare the next start with the last end. Overlap: make the last one longer. No overlap: add it."),
   ("Pseudocode: sort; out=[first]; for s,e: if s <= out[-1][1]: out[-1][1]=max(out[-1][1],e) else out.append([s,e]).", "Steps: sort. Start with the first. For each next one, merge or add. Return the list.")],
  "def merge_intervals(intervals):\n    out = []\n    for s, e in sorted(intervals):\n        if out and s <= out[-1][1]:\n            out[-1][1] = max(out[-1][1], e)\n        else:\n            out.append([s, e])\n    return out",
  bugs=[dict(rx=r"^\s*def\s+merge_intervals", unless=r"sort", tag="intervals not sorted",
             msg="what happens when the input is not sorted, like [[5,6],[1,3],[2,4]]?", why="Merging by neighbours only works if the intervals are ordered by start.")])

# ---------------- HARD ----------------
P("P07", "Longest Substring Without Repeating Characters", "Hard", "sliding window", "longest_unique", "longest_unique(s)",
  "Return the length of the longest substring that contains no repeated character.",
  "A string s", "An integer: the length of the longest such substring", "0 ≤ len(s) ≤ 20000",
  "an empty string, 'bbbbb', and 'abba' (the repeated letter may be OUTSIDE the current window)",
  "Sliding window: two pointers define a window with no repeats. Remember the last index of each character to move the left side in one jump. O(n).",
  [(["abcabcbb"], "3"), (["pwwkew"], "3")],
  w([("abcabcbb", 3), ("bbbbb", 1), ("pwwkew", 3), ("", 0), ("abba", 2), ("dvdf", 3)]),
  [("Checking every substring is too slow for 20000 characters. Can you keep a window and move it?", "Imagine a window over the text. When can you keep making the window bigger?"),
   ("Keep a window [left, right] with no repeated letters. What should happen to left when you meet a repeated letter?", "When a letter repeats inside the window, move the left side past the old copy."),
   ("Store the last index of each character in a dictionary. If it is inside the window (>= left), jump left to last+1. Careful with 'abba'.", "Write down where you last saw each letter. Use it to move the left side, but never move it backwards."),
   ("Pseudocode: left=0; for right,ch: if ch in last and last[ch]>=left: left=last[ch]+1; last[ch]=right; best=max(best,right-left+1).", "Steps: move right. If the letter repeats inside the window, move left. Remember the best size.")],
  "def longest_unique(s):\n    last, left, best = {}, 0, 0\n    for right, ch in enumerate(s):\n        if ch in last and last[ch] >= left:\n            left = last[ch] + 1\n        last[ch] = right\n        best = max(best, right - left + 1)\n    return best",
  big=[["".join(chr(0x100 + i) for i in range(20000))]])

P("P08", "Coin Change", "Hard", "dynamic programming", "coin_change", "coin_change(coins, amount)",
  "Given coin values (unlimited supply of each) and a target amount, return the fewest coins that make the amount, or -1 if it is impossible.",
  "A list of positive integers coins and an integer amount", "The fewest number of coins, or -1", "1 ≤ len(coins) ≤ 12; 0 ≤ amount ≤ 10000",
  "amount 0 (answer 0), an impossible amount, and coin sets where taking the biggest coin first fails, like [1,3,4] for 6",
  "Dynamic programming: the best answer for amount a is 1 + the best answer for a - c, over every coin c. Fill the table from 0 up to amount.",
  [([[1, 2, 5], 11], "3"), ([[2], 3], "-1")],
  [([[1, 2, 5], 11], 3), ([[2], 3], -1), ([[1], 0], 0), ([[1, 3, 4], 6], 2), ([[2, 5, 10], 27], 4), ([[5, 10], 7], -1)],
  [("Would always taking the biggest coin work? Try coins [1,3,4] and amount 6.", "Try [1,3,4] for 6. Is the biggest coin first really the best?"),
   ("Think small: if you know the best answer for every smaller amount, how can you get the answer for amount a?", "Solve the small amounts first and use them for the big ones."),
   ("Let dp[a] be the fewest coins for amount a. For each coin c <= a, try dp[a-c] + 1.", "dp[a] means the fewest coins for a. Look back one coin at a time."),
   ("Pseudocode: dp[0]=0, others infinity; for a in 1..amount: for c in coins: if c<=a: dp[a]=min(dp[a], dp[a-c]+1); return -1 if dp[amount] is infinity.", "Steps: dp[0]=0. Fill amounts upward. Use the best previous result plus one coin. If still infinity, answer -1.")],
  "def coin_change(coins, amount):\n    INF = float('inf')\n    dp = [0] + [INF] * amount\n    for a in range(1, amount + 1):\n        for c in coins:\n            if c <= a and dp[a - c] + 1 < dp[a]:\n                dp[a] = dp[a - c] + 1\n    return -1 if dp[amount] == INF else dp[amount]",
  bugs=[dict(rx=r"sort(ed)?\(.*reverse\s*=\s*True|\[::-1\]", unless=r"dp|memo|cache", tag="greedy choice",
             msg="does the biggest coin first always win? Try coins [1,3,4] and amount 6.", why="A greedy choice is not always optimal: 4+1+1 uses 3 coins but 3+3 uses 2.")],
  big=[[[1, 5, 10, 25, 50], 9999], [[7, 13, 29], 9973]])

P("P09", "Trapping Rain Water", "Hard", "two pointers", "trap", "trap(height)",
  "Given the heights of bars (each of width 1), return how many units of water are trapped between them after rain.",
  "A list of non-negative integers height", "An integer: units of trapped water", "1 ≤ n ≤ 30000",
  "a single bar, a valley like [3,0,3], strictly increasing bars (no water), and large inputs (O(n²) will time out)",
  "Water above a bar = min(tallest bar on its left, tallest bar on its right) - its height. Two pointers with running maxima do it in one pass, O(n) time and O(1) space.",
  [([[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]], "6"), ([[4, 2, 0, 3, 2, 5]], "9")],
  w([([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1], 6), ([4, 2, 0, 3, 2, 5], 9), ([1], 0), ([3, 0, 3], 3), ([1, 2, 3, 4], 0), ([5, 4, 1, 2], 1)]),
  [("Water above one bar depends on the walls to its left and right. What decides its height?", "Look at one bar. Which two walls hold the water above it?"),
   ("For bar i, the water level is min(highest bar on the left, highest bar on the right) minus height[i].", "Water above a bar = the shorter of the two tall walls, minus the bar."),
   ("Computing both maxima for every bar is O(n^2). Use two pointers and running left/right maxima instead.", "Walk from both ends. Always move the side with the smaller wall."),
   ("Pseudocode: l=0, r=n-1; while l<r: move the side with the smaller height, update its running max, add max - height to the total.", "Steps: two pointers at the ends. Move the lower side. Add the water. Stop when they meet.")],
  "def trap(height):\n    l, r = 0, len(height) - 1\n    lm = rm = total = 0\n    while l < r:\n        if height[l] < height[r]:\n            lm = max(lm, height[l])\n            total += lm - height[l]\n            l += 1\n        else:\n            rm = max(rm, height[r])\n            total += rm - height[r]\n            r -= 1\n    return total",
  big=[[[(i * 7919) % 1000 for i in range(30000)]]])

# ---------------- 21 more problems (hints are generated from `edge`, `concept` and `steps`; the AI mentor writes better ones live) ----------------
def Q(id, title, level, topic, fn, sig, statement, io, edge, concept, steps, ex, tests, sol, bugs=(), big=()):
    inp, out, con = io.split("|")
    hints = [(f"Say the task in your own words, then list the tricky inputs. Think about: {edge}.", "Say the problem in one simple sentence. Which inputs could break it?"),
             (f"Key idea: {concept}", "Think about what you must remember while you read the input."),
             ("Write your plan as 3-5 comments first. Then trace example 1 by hand and check that your plan gives the expected output.", "Write your steps in plain words. Try them on example 1."),
             (f"Pseudocode: {steps}", "Follow these steps one at a time: " + steps)]
    P(id, title, level, topic, fn, sig, statement, inp, out, con, edge, concept, ex, tests, hints, sol, bugs, big)

FB15 = ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"]
# ---- Easy
Q("P10", "FizzBuzz", "Easy", "loops and conditions", "fizzbuzz", "fizzbuzz(n)",
  "Return a list of strings for 1..n: 'Fizz' for multiples of 3, 'Buzz' for multiples of 5, 'FizzBuzz' for multiples of both, otherwise the number as a string.",
  "An integer n|A list of n strings|1 ≤ n ≤ 1000", "multiples of 15, n = 1, the order of your if-conditions",
  "Check the most specific condition (both 3 and 5) first, then the others.", "for i in 1..n: if i%15==0 add FizzBuzz; elif i%3==0 add Fizz; elif i%5==0 add Buzz; else add str(i).",
  [([3], '["1", "2", "Fizz"]'), ([5], '["1", "2", "Fizz", "4", "Buzz"]')],
  w([(3, FB15[:3]), (5, FB15[:5]), (15, FB15), (1, ["1"])]),
  "def fizzbuzz(n):\n    out = []\n    for i in range(1, n + 1):\n        if i % 15 == 0: out.append('FizzBuzz')\n        elif i % 3 == 0: out.append('Fizz')\n        elif i % 5 == 0: out.append('Buzz')\n        else: out.append(str(i))\n    return out")
Q("P11", "Sum of Digits", "Easy", "numbers and loops", "sum_digits", "sum_digits(n)",
  "Return the sum of the digits of a non-negative integer.", "A non-negative integer n|An integer: the digit sum|0 ≤ n ≤ 10^18", "n = 0, numbers with zeros like 1000",
  "Peel off the last digit with n % 10, then drop it with n // 10 (or turn the number into text).", "total=0; while n>0: total += n%10; n //= 10; return total.",
  [([123], "6"), ([9], "9")], w([(123, 6), (0, 0), (9, 9), (1000, 1), (98765, 35)]),
  "def sum_digits(n):\n    total = 0\n    while n > 0:\n        total += n % 10\n        n //= 10\n    return total")
Q("P12", "Valid Anagram", "Easy", "sorting and counting", "is_anagram", "is_anagram(a, b)",
  "Return True if b is a rearrangement of the letters of a (case-sensitive).", "Two strings a and b|True or False|0 ≤ len ≤ 5000", "different lengths, repeated letters, upper vs lower case",
  "Two words are anagrams if they have the same letters with the same counts. Sorting both, or counting letters, shows that.", "if lengths differ return False; return sorted(a) == sorted(b) (or compare letter counts).",
  [(["listen", "silent"], "true"), (["rat", "car"], "false")],
  [(["listen", "silent"], True), (["rat", "car"], False), (["a", "a"], True), (["aabb", "abab"], True), (["ab", "a"], False), (["Aa", "aa"], False)],
  "def is_anagram(a, b):\n    return sorted(a) == sorted(b)")
Q("P13", "Second Largest", "Easy", "loops and duplicates", "second_largest", "second_largest(nums)",
  "Return the second largest DISTINCT value in the list, or -1 if there is no such value.", "A list of integers nums|An integer|1 ≤ n ≤ 1000", "all values equal, a single value, the maximum appearing twice like [5,5,4]",
  "Distinct means duplicates count once. Remove duplicates first, or track the largest and second largest while scanning.", "u = sorted(set(nums)); return u[-2] if len(u) > 1 else -1.",
  [([[3, 1, 4, 1, 5]], "4"), ([[2, 2, 2]], "-1")], w([([3, 1, 4, 1, 5], 4), ([2, 2, 2], -1), ([1, 2], 1), ([-1, -5, -3], -3), ([10], -1), ([5, 5, 4], 4)]),
  "def second_largest(nums):\n    u = sorted(set(nums))\n    return u[-2] if len(u) > 1 else -1",
  bugs=[dict(rx=r"\[-2\]", unless=r"set\(", tag="duplicates not handled", msg="what if the largest value appears twice, like [5, 5, 4]?", why="Taking the second item from the end of the sorted list returns the maximum again when it is duplicated.")])
Q("P14", "Missing Number", "Easy", "math and sets", "missing_number", "missing_number(nums)",
  "nums holds n distinct integers taken from 0..n. Return the one number in 0..n that is missing.", "A list nums of n distinct integers in 0..n|The missing integer|1 ≤ n ≤ 10000", "the missing number is 0, or n itself",
  "The sum 0+1+...+n is n(n+1)/2. The difference to the actual sum is the missing number.", "n = len(nums); return n*(n+1)//2 - sum(nums).",
  [([[3, 0, 1]], "2"), ([[0, 1]], "2")], w([([3, 0, 1], 2), ([0, 1], 2), ([9, 6, 4, 2, 3, 5, 7, 0, 1], 8), ([0], 1), ([1], 0)]),
  "def missing_number(nums):\n    n = len(nums)\n    return n * (n + 1) // 2 - sum(nums)")
Q("P15", "Fibonacci Number", "Easy", "iteration vs recursion", "fib", "fib(n)",
  "Return the n-th Fibonacci number with fib(0)=0 and fib(1)=1.", "An integer n|An integer|0 ≤ n ≤ 90", "n = 0 and n = 1, and large n (a naive recursive solution is far too slow)",
  "Each value only needs the previous two, so keep two variables and move forward n times.", "a,b = 0,1; repeat n times: a,b = b,a+b; return a.",
  [([10], "55"), ([1], "1")], w([(0, 0), (1, 1), (10, 55), (20, 6765)]),
  "def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a", big=[[80]])
Q("P16", "Remove Duplicates (keep order)", "Easy", "sets and order", "unique", "unique(nums)",
  "Return a new list with duplicates removed, keeping the first occurrence of each value in its original order.", "A list of integers nums|A list without duplicates, in original order|0 ≤ n ≤ 1000", "an empty list, all equal values, order must not change",
  "A set remembers what you saw, but a set alone does not keep order. Use a set to check and a list to build the answer.", "seen=set(); out=[]; for x: if x not in seen: add to seen and out; return out.",
  [([[1, 2, 2, 3, 1]], "[1, 2, 3]")], w([([1, 2, 2, 3, 1], [1, 2, 3]), ([], []), ([5, 5, 5], [5]), ([3, 1, 2], [3, 1, 2]), ([-1, -1, 0], [-1, 0])]),
  "def unique(nums):\n    seen, out = set(), []\n    for x in nums:\n        if x not in seen:\n            seen.add(x)\n            out.append(x)\n    return out",
  bugs=[dict(rx=r"list\(set\(", unless=r"sorted|seen", tag="order lost", msg="does a set keep the original order of the items?", why="Converting to a set forgets the original order, so [3, 1, 2] may come back in a different order.")])
# ---- Medium
Q("P17", "Binary Search", "Medium", "divide and conquer", "binary_search", "binary_search(nums, target)",
  "nums is sorted ascending with distinct values. Return the index of target, or -1 if it is not there.", "A sorted list nums and an integer target|An index or -1|1 ≤ n ≤ 10^6", "target smaller than all, bigger than all, one element",
  "Because the list is sorted, compare with the middle element and throw away half of the list each step: O(log n).", "lo=0, hi=n-1; while lo<=hi: mid=(lo+hi)//2; if nums[mid]==target return mid; if smaller go right (lo=mid+1) else go left (hi=mid-1); return -1.",
  [([[-1, 0, 3, 5, 9, 12], 9], "4"), ([[-1, 0, 3, 5, 9, 12], 2], "-1")],
  [([[-1, 0, 3, 5, 9, 12], 9], 4), ([[-1, 0, 3, 5, 9, 12], 2], -1), ([[5], 5], 0), ([[1, 2, 3, 4], 1], 0), ([[1, 2, 3, 4], 4], 3), ([[1, 2, 3, 4], 5], -1)],
  "def binary_search(nums, target):\n    lo, hi = 0, len(nums) - 1\n    while lo <= hi:\n        mid = (lo + hi) // 2\n        if nums[mid] == target: return mid\n        if nums[mid] < target: lo = mid + 1\n        else: hi = mid - 1\n    return -1",
  bugs=[dict(rx=r"\.index\(", tag="linear search", msg="list.index scans the whole list. The list is sorted, what could you do with that?", why="A full scan ignores the sorted order, so it is O(n) instead of O(log n).")])
Q("P18", "Maximum Subarray", "Medium", "Kadane / dynamic programming", "max_subarray", "max_subarray(nums)",
  "Return the largest possible sum of a non-empty contiguous part of the list.", "A non-empty list of integers nums|An integer: the best sum|1 ≤ n ≤ 20000", "all numbers negative, one element, and a large list (checking every pair of ends is too slow)",
  "At each position decide: extend the previous running sum, or start fresh here. Keep the best seen so far (Kadane).", "best=cur=nums[0]; for x in rest: cur=max(x, cur+x); best=max(best,cur); return best.",
  [([[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "6"), ([[1]], "1")], w([([-2, 1, -3, 4, -1, 2, 1, -5, 4], 6), ([1], 1), ([5, 4, -1, 7, 8], 23), ([-3, -1, -2], -1), ([0, 0], 0)]),
  "def max_subarray(nums):\n    best = cur = nums[0]\n    for x in nums[1:]:\n        cur = max(x, cur + x)\n        best = max(best, cur)\n    return best", big=[[[(i * 37) % 101 - 50 for i in range(20000)]]],
  bugs=[dict(rx=r"^\s*(best|max_sum|maxsum|ans|result|res|maxi|cur|current)\s*=\s*0\s*$", tag="start value too high", msg="what if every number is negative, like [-3, -1, -2]?", why="Starting at 0 means an empty sum of 0 beats every negative answer, but the subarray must be non-empty.")])
Q("P19", "Best Time to Buy and Sell Stock", "Medium", "one pass / running minimum", "max_profit", "max_profit(prices)",
  "prices[i] is the price on day i. Buy once, then sell on a LATER day. Return the maximum profit, or 0 if no profit is possible.", "A list of integers prices|An integer: the maximum profit|1 ≤ n ≤ 20000", "prices only go down, one day, selling before buying is not allowed",
  "While scanning, remember the lowest price so far. The best profit today is price - lowest so far.", "lo=inf; best=0; for p: lo=min(lo,p); best=max(best,p-lo); return best.",
  [([[7, 1, 5, 3, 6, 4]], "5"), ([[7, 6, 4, 3, 1]], "0")], w([([7, 1, 5, 3, 6, 4], 5), ([7, 6, 4, 3, 1], 0), ([1], 0), ([2, 4, 1], 2), ([3, 3], 0)]),
  "def max_profit(prices):\n    lo, best = float('inf'), 0\n    for p in prices:\n        lo = min(lo, p)\n        best = max(best, p - lo)\n    return best", big=[[[(i * 7919) % 10007 for i in range(20000)]]])
Q("P20", "Climbing Stairs", "Medium", "dynamic programming", "climb_stairs", "climb_stairs(n)",
  "You climb n stairs taking 1 or 2 steps at a time. Return the number of distinct ways to reach the top.", "An integer n|An integer: number of ways|1 ≤ n ≤ 90", "n = 1, n = 2, and large n (plain recursion repeats the same work again and again)",
  "ways(n) = ways(n-1) + ways(n-2): you arrive from one step or two steps below. Store the last two values.", "a=1,b=1; repeat n-1 times: a,b = b,a+b; return b.",
  [([3], "3"), ([5], "8")], w([(1, 1), (2, 2), (3, 3), (5, 8), (10, 89)]),
  "def climb_stairs(n):\n    a, b = 1, 1\n    for _ in range(n - 1):\n        a, b = b, a + b\n    return b", big=[[60]])
Q("P21", "Product of Array Except Self", "Medium", "prefix and suffix products", "product_except_self", "product_except_self(nums)",
  "Return a list where out[i] is the product of all numbers except nums[i]. Do not use division.", "A list of integers nums (n ≥ 2)|A list of n products|2 ≤ n ≤ 3000", "zeros in the list (one zero, two zeros), negative numbers",
  "out[i] = (product of everything to the left of i) x (product of everything to the right of i). Build both with two passes.", "out[i] = product of left part (forward pass); then multiply by product of right part (backward pass).",
  [([[1, 2, 3, 4]], "[24, 12, 8, 6]")], w([([1, 2, 3, 4], [24, 12, 8, 6]), ([-1, 1, 0, -3, 3], [0, 0, 9, 0, 0]), ([2, 3], [3, 2]), ([0, 0], [0, 0]), ([5, 1], [1, 5])]),
  "def product_except_self(nums):\n    n = len(nums)\n    out = [1] * n\n    p = 1\n    for i in range(n):\n        out[i] = p\n        p *= nums[i]\n    p = 1\n    for i in range(n - 1, -1, -1):\n        out[i] *= p\n        p *= nums[i]\n    return out",
  bugs=[dict(rx=r"\s//?\s", tag="division used", msg="the task forbids division, and a zero in the list breaks it. How can you avoid dividing?", why="Dividing the total product by nums[i] fails when nums[i] is 0.")])
Q("P22", "Rotate List", "Medium", "slicing and modulo", "rotate", "rotate(nums, k)",
  "Return a NEW list: nums rotated to the right by k steps (k may be larger than the length).", "A list nums and an integer k ≥ 0|The rotated list|1 ≤ n ≤ 1000, 0 ≤ k ≤ 10^9", "k = 0, k larger than the list, k equal to the length",
  "Rotating by n steps gives the same list, so only k % n matters. Then the answer is the last k items followed by the rest.", "k = k % n; return nums[n-k:] + nums[:n-k].",
  [([[1, 2, 3, 4, 5, 6, 7], 3], "[5, 6, 7, 1, 2, 3, 4]")],
  [([[1, 2, 3, 4, 5, 6, 7], 3], [5, 6, 7, 1, 2, 3, 4]), ([[-1, -100, 3, 99], 2], [3, 99, -1, -100]), ([[1, 2], 5], [2, 1]), ([[1], 10], [1]), ([[1, 2, 3], 0], [1, 2, 3])],
  "def rotate(nums, k):\n    n = len(nums)\n    k %= n\n    return nums[n - k:] + nums[:n - k]",
  bugs=[dict(rx=r"^\s*def\s+rotate", unless=r"%", tag="k larger than the list", msg="what if k is bigger than the list, like k = 5 for [1, 2]?", why="Without k % n, large k breaks the slicing or makes the loop run too long.")])
Q("P23", "Count Primes", "Medium", "sieve of Eratosthenes", "count_primes", "count_primes(n)",
  "Return how many prime numbers are strictly less than n.", "An integer n|An integer: count of primes below n|0 ≤ n ≤ 10^6", "n = 0, 1, 2 (no primes), and n = 10^6 (checking every number one by one is too slow)",
  "Instead of testing each number, cross out the multiples of every prime you find (the sieve). What remains is prime.", "mark all as prime; for i from 2 while i*i<n: if i is prime, mark i*i, i*i+i, ... as not prime; count the marks.",
  [([10], "4")], w([(10, 4), (0, 0), (1, 0), (2, 0), (3, 1), (100, 25)]),
  "def count_primes(n):\n    if n < 3: return 0\n    sieve = bytearray([1]) * n\n    sieve[0] = sieve[1] = 0\n    for i in range(2, int(n ** 0.5) + 1):\n        if sieve[i]:\n            sieve[i * i::i] = bytearray(len(range(i * i, n, i)))\n    return sum(sieve)", big=[[1000000]])
Q("P24", "Daily Temperatures", "Medium", "monotonic stack", "daily_temperatures", "daily_temperatures(temps)",
  "For each day, return how many days you must wait for a warmer temperature (0 if there is none).", "A list of integers temps|A list of waiting days|1 ≤ n ≤ 30000", "a decreasing list (no warmer day), one day, equal temperatures",
  "Keep a stack of days that are still waiting for a warmer day. A new warmer temperature answers all colder days on top of the stack.", "stack of indices; for i,t: while stack and temps[top] < t: pop j and set out[j]=i-j; push i.",
  [([[73, 74, 75, 71, 69, 72, 76, 73]], "[1, 1, 4, 2, 1, 1, 0, 0]")],
  w([([73, 74, 75, 71, 69, 72, 76, 73], [1, 1, 4, 2, 1, 1, 0, 0]), ([30, 40, 50, 60], [1, 1, 1, 0]), ([30, 60, 90], [1, 1, 0]), ([50], [0]), ([90, 80, 70], [0, 0, 0])]),
  "def daily_temperatures(temps):\n    out, st = [0] * len(temps), []\n    for i, t in enumerate(temps):\n        while st and temps[st[-1]] < t:\n            j = st.pop()\n            out[j] = i - j\n        st.append(i)\n    return out", big=[[list(range(30000, 0, -1))]])
# ---- Hard
Q("P25", "Longest Increasing Subsequence", "Hard", "dynamic programming + binary search", "lis_length", "lis_length(nums)",
  "Return the length of the longest strictly increasing subsequence (items keep their order but need not be next to each other).", "A list of integers nums|An integer: the length|1 ≤ n ≤ 30000", "all equal, strictly decreasing, and a large sorted list (O(n^2) is too slow)",
  "Keep a list 'tails' where tails[i] is the smallest possible last value of an increasing subsequence of length i+1. It stays sorted, so use binary search.", "tails=[]; for x: find first position i with tails[i] >= x (binary search); if none append x else tails[i]=x; return len(tails).",
  [([[10, 9, 2, 5, 3, 7, 101, 18]], "4")], w([([10, 9, 2, 5, 3, 7, 101, 18], 4), ([0, 1, 0, 3, 2, 3], 4), ([7, 7, 7], 1), ([1], 1), ([5, 4, 3, 2, 1], 1)]),
  "def lis_length(nums):\n    import bisect\n    tails = []\n    for x in nums:\n        i = bisect.bisect_left(tails, x)\n        if i == len(tails): tails.append(x)\n        else: tails[i] = x\n    return len(tails)", big=[[list(range(30000))]])
Q("P26", "Edit Distance", "Hard", "2D dynamic programming", "edit_distance", "edit_distance(a, b)",
  "Return the minimum number of single-character insertions, deletions or replacements needed to turn string a into string b.", "Two strings a and b|An integer: the minimum number of edits|0 ≤ len ≤ 800", "one or both strings empty, equal strings, strings of different length",
  "Let dp[i][j] be the edit distance between the first i letters of a and the first j letters of b. Each cell depends on three neighbours.", "dp[i][0]=i, dp[0][j]=j; dp[i][j] = dp[i-1][j-1] if letters equal else 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1]).",
  [(["horse", "ros"], "3")], [(["horse", "ros"], 3), (["intention", "execution"], 5), (["", ""], 0), (["abc", ""], 3), (["kitten", "sitting"], 3), (["same", "same"], 0)],
  "def edit_distance(a, b):\n    prev = list(range(len(b) + 1))\n    for i in range(1, len(a) + 1):\n        cur = [i] + [0] * len(b)\n        for j in range(1, len(b) + 1):\n            cost = 0 if a[i - 1] == b[j - 1] else 1\n            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)\n        prev = cur\n    return prev[-1]", big=[["ab" * 400, "ba" * 400]])
Q("P27", "Largest Rectangle in Histogram", "Hard", "monotonic stack", "largest_rectangle", "largest_rectangle(heights)",
  "Bars of width 1 have the given heights. Return the area of the largest rectangle that fits inside the histogram.", "A list of non-negative integers heights|An integer: the largest area|1 ≤ n ≤ 30000", "zeros, equal heights, one bar, and large inputs (checking every pair of bars is too slow)",
  "For each bar, find how far it can extend to the left and right before meeting a shorter bar. A stack of increasing heights finds both limits in one pass.", "stack of (start, height); for each bar (add a 0 at the end): pop taller bars, compute height*(i-start) for each popped, push (start, h).",
  [([[2, 1, 5, 6, 2, 3]], "10")], w([([2, 1, 5, 6, 2, 3], 10), ([2, 4], 4), ([1], 1), ([6, 2, 5, 4, 5, 1, 6], 12), ([0, 0], 0), ([3, 3, 3], 9)]),
  "def largest_rectangle(heights):\n    stack, best = [], 0\n    for i, h in enumerate(heights + [0]):\n        start = i\n        while stack and stack[-1][1] >= h:\n            s, hh = stack.pop()\n            best = max(best, hh * (i - s))\n            start = s\n        stack.append((start, h))\n    return best", big=[[[(i * 37) % 1000 for i in range(30000)]]])
Q("P28", "Sliding Window Maximum", "Hard", "monotonic deque", "sliding_max", "sliding_max(nums, k)",
  "For every window of k consecutive numbers, return its maximum. The result has n - k + 1 values.", "A list nums and a window size k|A list of window maximums|1 ≤ k ≤ n ≤ 60000", "k = 1, k = n, decreasing values, and large k (taking max() of every window is too slow)",
  "Keep a deque of indices whose values are in decreasing order. The front is always the maximum of the current window.", "deque of indices; for each i: pop back while nums[back] <= nums[i]; push i; pop front if it left the window; if i >= k-1 output nums[front].",
  [([[1, 3, -1, -3, 5, 3, 6, 7], 3], "[3, 3, 5, 5, 6, 7]")],
  [([[1, 3, -1, -3, 5, 3, 6, 7], 3], [3, 3, 5, 5, 6, 7]), ([[1], 1], [1]), ([[9, 11], 2], [11]), ([[4, -2], 1], [4, -2]), ([[1, -1], 1], [1, -1])],
  "def sliding_max(nums, k):\n    from collections import deque\n    dq, out = deque(), []\n    for i, x in enumerate(nums):\n        while dq and nums[dq[-1]] <= x: dq.pop()\n        dq.append(i)\n        if dq[0] <= i - k: dq.popleft()\n        if i >= k - 1: out.append(nums[dq[0]])\n    return out", big=[[list(range(60000, 0, -1)), 10000]])
Q("P29", "N-Queens (count solutions)", "Hard", "backtracking", "n_queens", "n_queens(n)",
  "Place n queens on an n x n board so that none attack each other (same row, column or diagonal). Return the number of different solutions.", "An integer n|An integer: number of solutions|1 ≤ n ≤ 9", "n = 1 (one solution), n = 2 and 3 (no solutions)",
  "Place one queen per row. Keep sets of used columns and diagonals (r-c and r+c) so you can reject a square in O(1). Undo each choice after exploring it (backtracking).", "go(row): if row==n return 1; for each col not in cols/diag sets: place, total += go(row+1), remove; return total.",
  [([4], "2"), ([5], "10")], w([(1, 1), (2, 0), (3, 0), (4, 2), (5, 10), (6, 4), (8, 92)]),
  "def n_queens(n):\n    cols, d1, d2 = set(), set(), set()\n    def go(r):\n        if r == n: return 1\n        t = 0\n        for c in range(n):\n            if c in cols or r - c in d1 or r + c in d2: continue\n            cols.add(c); d1.add(r - c); d2.add(r + c)\n            t += go(r + 1)\n            cols.discard(c); d1.discard(r - c); d2.discard(r + c)\n        return t\n    return go(0)")
Q("P30", "Word Break", "Hard", "dynamic programming on strings", "word_break", "word_break(s, words)",
  "Return True if the string s can be split into a sequence of words from the list (words may be reused).", "A string s and a list of words|True or False|1 ≤ len(s) ≤ 3000", "no valid split, reused words, and a long string like 'aaaa...ab' (trying every split recursively is exponential)",
  "Let ok[i] mean 'the first i letters can be built'. ok[i] is true if some earlier ok[j] is true and s[j:i] is a word.", "ok[0]=True; for i in 1..n: for j in 0..i-1: if ok[j] and s[j:i] in words: ok[i]=True; return ok[n].",
  [(["leetcode", ["leet", "code"]], "true")],
  [(["leetcode", ["leet", "code"]], True), (["applepenapple", ["apple", "pen"]], True), (["catsandog", ["cats", "dog", "sand", "and", "cat"]], False), (["a", ["b"]], False), (["aaaaaaa", ["aaaa", "aaa"]], True)],
  "def word_break(s, words):\n    ok = [True] + [False] * len(s)\n    ws = set(words)\n    for i in range(1, len(s) + 1):\n        for j in range(i):\n            if ok[j] and s[j:i] in ws:\n                ok[i] = True\n                break\n    return ok[len(s)]", big=[["a" * 40 + "b", ["a", "aa"]]])

# big tests: expected value comes from the (trusted) reference solution
for _p in BANK.values():
    ns = {}
    exec(_p["sol"], ns)
    for a in _p["big"]:
        _p["tests"].append((a, ns[_p["fn"]](*copy.deepcopy(a))))
