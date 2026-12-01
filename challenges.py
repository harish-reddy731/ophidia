"""Curated coding challenges for the Python coding platform."""

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class TestCase:
    """Single test case for a coding challenge."""

    args: list[Any]
    expected: Any
    hidden: bool = False
    description: str = ""


@dataclass(frozen=True)
class Challenge:
    """Definition of a coding challenge."""

    id: str
    title: str
    difficulty: str
    tags: list[str]
    description: str
    examples: list[dict[str, str]]
    constraints: list[str]
    hints: list[str]
    function_name: str
    starter_code: str
    test_cases: list[TestCase]

    def to_public_dict(self) -> dict[str, Any]:
        """Return challenge data without hidden test cases."""
        data = asdict(self)
        data["test_cases"] = [
            {
                "args": tc.args,
                "expected": tc.expected,
                "description": tc.description,
            }
            for tc in self.test_cases
            if not tc.hidden
        ]
        data["total_tests"] = len(self.test_cases)
        return data


CHALLENGES: list[Challenge] = [
    Challenge(
        id="two-sum",
        title="Two Sum",
        difficulty="Easy",
        tags=["Arrays", "Hash Table"],
        description=(
            "Given a list of integers `nums` and an integer `target`, return the "
            "indices of the two numbers such that they add up to `target`.\n\n"
            "You may assume that each input has exactly one solution, and you may "
            "not use the same element twice. Return the indices in ascending order."
        ),
        examples=[
            {
                "input": "nums = [2, 7, 11, 15], target = 9",
                "output": "[0, 1]",
                "explanation": "nums[0] + nums[1] == 9, so return [0, 1].",
            },
            {
                "input": "nums = [3, 2, 4], target = 6",
                "output": "[1, 2]",
                "explanation": "nums[1] + nums[2] == 6.",
            },
        ],
        constraints=[
            "2 <= len(nums) <= 10^4",
            "-10^9 <= nums[i] <= 10^9",
            "Exactly one valid answer exists.",
        ],
        hints=[
            "A brute-force nested loop takes O(n^2). Can you store seen values in a dictionary?",
            "For each number x, check if (target - x) is already in your hash map.",
        ],
        function_name="two_sum",
        starter_code=(
            "def two_sum(nums: list[int], target: int) -> list[int]:\n"
            "    # Write your solution here\n"
            "    seen = {}\n"
            "    for i, num in enumerate(nums):\n"
            "        complement = target - num\n"
            "        if complement in seen:\n"
            "            return [seen[complement], i]\n"
            "        seen[num] = i\n"
            "    return []\n"
        ),
        test_cases=[
            TestCase([[2, 7, 11, 15], 9], [0, 1], description="Basic sorted pair"),
            TestCase([[3, 2, 4], 6], [1, 2], description="Unsorted array"),
            TestCase([[3, 3], 6], [0, 1], hidden=True, description="Duplicate values"),
            TestCase([[-3, 4, 3, 90], 0], [0, 2], hidden=True, description="Negative numbers"),
        ],
    ),
    Challenge(
        id="valid-palindrome",
        title="Valid Palindrome",
        difficulty="Easy",
        tags=["Strings", "Two Pointers"],
        description=(
            "A phrase is a palindrome if, after converting all uppercase letters into "
            "lowercase letters and removing all non-alphanumeric characters, it reads "
            "the same forward and backward.\n\n"
            "Given a string `s`, return `True` if it is a palindrome, or `False` otherwise."
        ),
        examples=[
            {
                "input": 's = "A man, a plan, a canal: Panama"',
                "output": "True",
                "explanation": '"amanaplanacanalpanama" is a palindrome.',
            },
            {
                "input": 's = "race a car"',
                "output": "False",
                "explanation": '"raceacar" is not a palindrome.',
            },
        ],
        constraints=[
            "1 <= len(s) <= 2 * 10^5",
            "s consists only of printable ASCII characters.",
        ],
        hints=[
            "Use `ch.isalnum()` and `ch.lower()` to normalize characters.",
            "You can use two pointers from both ends to avoid extra memory.",
        ],
        function_name="is_palindrome",
        starter_code=(
            "def is_palindrome(s: str) -> bool:\n"
            "    # Return True if s is a palindrome, False otherwise\n"
            "    pass\n"
        ),
        test_cases=[
            TestCase(["A man, a plan, a canal: Panama"], True, description="Classic phrase"),
            TestCase(["race a car"], False, description="Non-palindrome"),
            TestCase([" "], True, hidden=True, description="Whitespace only"),
            TestCase(["0P"], False, hidden=True, description="Alphanumeric mix"),
        ],
    ),
    Challenge(
        id="fizz-buzz",
        title="FizzBuzz",
        difficulty="Easy",
        tags=["Math", "Simulation"],
        description=(
            "Given an integer `n`, return a list of strings `answer` (1-indexed) where:\n"
            '- `answer[i-1] == "FizzBuzz"` if `i` is divisible by 3 and 5.\n'
            '- `answer[i-1] == "Fizz"` if `i` is divisible by 3.\n'
            '- `answer[i-1] == "Buzz"` if `i` is divisible by 5.\n'
            "- `answer[i-1] == str(i)` if none of the above conditions are true."
        ),
        examples=[
            {
                "input": "n = 5",
                "output": '["1", "2", "Fizz", "4", "Buzz"]',
                "explanation": "3 is divisible by 3, 5 is divisible by 5.",
            },
        ],
        constraints=["1 <= n <= 10^4"],
        hints=["Check divisibility by 15 (both 3 and 5) before checking 3 or 5 individually."],
        function_name="fizz_buzz",
        starter_code=(
            "def fizz_buzz(n: int) -> list[str]:\n"
            "    # Write your solution here\n"
            "    pass\n"
        ),
        test_cases=[
            TestCase([3], ["1", "2", "Fizz"], description="n = 3"),
            TestCase([5], ["1", "2", "Fizz", "4", "Buzz"], description="n = 5"),
            TestCase(
                [15],
                [
                    "1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8",
                    "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz",
                ],
                hidden=True,
                description="n = 15 with FizzBuzz",
            ),
        ],
    ),
    Challenge(
        id="group-anagrams",
        title="Group Anagrams",
        difficulty="Medium",
        tags=["Strings", "Hash Table", "Sorting"],
        description=(
            "Given an array of strings `strs`, group the anagrams together.\n\n"
            "To make output deterministic for testing, sort each group alphabetically "
            "and sort the list of groups by their first element."
        ),
        examples=[
            {
                "input": 'strs = ["eat", "tea", "tan", "ate", "nat", "bat"]',
                "output": '[["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]',
                "explanation": "Words with identical character counts are grouped together.",
            },
        ],
        constraints=[
            "1 <= len(strs) <= 10^4",
            "0 <= len(strs[i]) <= 100",
            "strs[i] consists of lowercase English letters.",
        ],
        hints=[
            "Two strings are anagrams if and only if their sorted character tuples are equal.",
            "Use `collections.defaultdict(list)` keyed by `tuple(sorted(word))`.",
        ],
        function_name="group_anagrams",
        starter_code=(
            "def group_anagrams(strs: list[str]) -> list[list[str]]:\n"
            "    # Group anagrams, sort each group, and sort groups\n"
            "    pass\n"
        ),
        test_cases=[
            TestCase(
                [["eat", "tea", "tan", "ate", "nat", "bat"]],
                [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]],
                description="Standard anagram groups",
            ),
            TestCase([[""]], [[""]], description="Single empty string"),
            TestCase([["a"]], [["a"]], hidden=True, description="Single character"),
        ],
    ),
    Challenge(
        id="merge-intervals",
        title="Merge Intervals",
        difficulty="Medium",
        tags=["Arrays", "Sorting", "Intervals"],
        description=(
            "Given an array of `intervals` where `intervals[i] = [start_i, end_i]`, "
            "merge all overlapping intervals and return an array of the non-overlapping "
            "intervals that cover all the intervals in the input."
        ),
        examples=[
            {
                "input": "intervals = [[1, 3], [2, 6], [8, 10], [15, 18]]",
                "output": "[[1, 6], [8, 10], [15, 18]]",
                "explanation": "[1, 3] and [2, 6] overlap and merge into [1, 6].",
            },
        ],
        constraints=[
            "1 <= len(intervals) <= 10^4",
            "intervals[i][0] <= intervals[i][1]",
        ],
        hints=[
            "Sort intervals by their start time first.",
            "Compare the current interval's start with the last merged interval's end.",
        ],
        function_name="merge_intervals",
        starter_code=(
            "def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:\n"
            "    # Write your solution here\n"
            "    pass\n"
        ),
        test_cases=[
            TestCase(
                [[[1, 3], [2, 6], [8, 10], [15, 18]]],
                [[1, 6], [8, 10], [15, 18]],
                description="Standard overlapping intervals",
            ),
            TestCase([[[1, 4], [4, 5]]], [[1, 5]], description="Touching endpoints"),
            TestCase(
                [[[1, 4], [0, 4]]],
                [[0, 4]],
                hidden=True,
                description="Unsorted input",
            ),
            TestCase(
                [[[1, 4], [2, 3]]],
                [[1, 4]],
                hidden=True,
                description="Contained interval",
            ),
        ],
    ),
    Challenge(
        id="longest-substring",
        title="Longest Substring Without Repeating",
        difficulty="Medium",
        tags=["Strings", "Sliding Window"],
        description=(
            "Given a string `s`, find the length of the longest substring without "
            "repeating characters."
        ),
        examples=[
            {
                "input": 's = "abcabcbb"',
                "output": "3",
                "explanation": 'The answer is "abc", with length 3.',
            },
            {
                "input": 's = "bbbbb"',
                "output": "1",
                "explanation": 'The answer is "b", with length 1.',
            },
        ],
        constraints=["0 <= len(s) <= 5 * 10^4"],
        hints=[
            "Maintain a sliding window `[left, right]` and a dictionary of last-seen character indices.",
            "When a duplicate character is seen inside the window, jump `left` past its previous index.",
        ],
        function_name="length_of_longest_substring",
        starter_code=(
            "def length_of_longest_substring(s: str) -> int:\n"
            "    # Write your solution here\n"
            "    pass\n"
        ),
        test_cases=[
            TestCase(["abcabcbb"], 3, description="Repeating pattern"),
            TestCase(["bbbbb"], 1, description="All identical"),
            TestCase(["pwwkew"], 3, hidden=True, description="Middle repeat"),
            TestCase([""], 0, hidden=True, description="Empty string"),
        ],
    ),
    Challenge(
        id="coin-change",
        title="Coin Change",
        difficulty="Hard",
        tags=["Dynamic Programming", "BFS"],
        description=(
            "You are given an integer array `coins` representing coins of different "
            "denominations and an integer `amount` representing a total amount of money.\n\n"
            "Return the fewest number of coins that you need to make up that amount. "
            "If that amount of money cannot be made up by any combination of the coins, return `-1`."
        ),
        examples=[
            {
                "input": "coins = [1, 2, 5], amount = 11",
                "output": "3",
                "explanation": "11 = 5 + 5 + 1",
            },
            {
                "input": "coins = [2], amount = 3",
                "output": "-1",
                "explanation": "Cannot make 3 using only 2-unit coins.",
            },
        ],
        constraints=[
            "1 <= len(coins) <= 12",
            "0 <= amount <= 10^4",
        ],
        hints=[
            "Use bottom-up dynamic programming where `dp[x]` is the minimum coins for amount `x`.",
            "Initialize `dp = [amount + 1] * (amount + 1)` and `dp[0] = 0`.",
        ],
        function_name="coin_change",
        starter_code=(
            "def coin_change(coins: list[int], amount: int) -> int:\n"
            "    # Write your solution here\n"
            "    pass\n"
        ),
        test_cases=[
            TestCase([[1, 2, 5], 11], 3, description="Standard coins"),
            TestCase([[2], 3], -1, description="Impossible amount"),
            TestCase([[1], 0], 0, hidden=True, description="Zero amount"),
            TestCase([[186, 419, 83, 408], 6249], 20, hidden=True, description="Non-greedy case"),
        ],
    ),
]

CHALLENGE_MAP: dict[str, Challenge] = {c.id: c for c in CHALLENGES}
