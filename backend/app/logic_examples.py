"""Deterministic reference implementations validating the reviewed 3.2 examples.

These functions are only used for curriculum quality checks, not arbitrary
learner-supplied source execution. They have no external side effects.
"""


def eligible(age: int, minimum: int) -> str:
    return 'Eligible' if age >= minimum else 'Not yet eligible'


def counter(initial: int, increments: int) -> int:
    result = initial
    for _ in range(increments):
        result += 1
    return result


def delivery(subtotal: int, threshold: int, fee: int) -> int:
    return subtotal + (0 if subtotal >= threshold else fee)


def split(bill: int, people: int):
    return bill / people if people > 0 else 'Invalid group'


def parity(number: int) -> str:
    return 'Even' if number % 2 == 0 else 'Odd'


def largest(a: int, b: int, c: int) -> int:
    result = a
    if b > result:
        result = b
    if c > result:
        result = c
    return result


def fahrenheit(celsius: int) -> int:
    return celsius * 9 / 5 + 32


def swap(a: int, b: int) -> str:
    temporary = a
    a = b
    b = temporary
    return f'{a}, {b}'


def passmark(score: int) -> str:
    if score < 0 or score > 100:
        return 'Invalid'
    if score >= 50:
        return 'Pass'
    return 'Retry'


def member_delivery(is_member: bool, total: int) -> str:
    return 'Free delivery' if is_member and total >= 50 else 'Delivery fee'


def sum_n(n: int) -> int:
    total = 0
    for i in range(1, n + 1):
        total += i
    return total


def count_even(values: list[int]) -> int:
    result = 0
    for item in values:
        if item % 2 == 0:
            result += 1
    return result


def maximum(values: list[int]):
    if not values:
        return 'No maximum'
    result = values[0]
    for v in values[1:]:
        if v > result:
            result = v
    return result


def frequency(values: list[int], target: int) -> int:
    result = 0
    for v in values:
        if v == target:
            result += 1
    return result


def area(width: int, height: int) -> int:
    return width * height


def discount(price: int, rate: int):
    return price * (1 - rate / 100)


def factorial(n: int) -> int:
    if n < 0:
        raise ValueError('Negative factorial input unsupported')
    if n == 0:
        return 1
    return n * factorial(n-1)


def recursive_sum(n: int) -> int:
    if n < 0:
        raise ValueError('Negative input unsupported')
    if n == 0:
        return 0
    return n + recursive_sum(n-1)


def linear_search(values: list[int], target: int) -> int:
    for i, v in enumerate(values):
        if v == target:
            return i
    return -1


def binary_search(values: list[int], target: int) -> int:
    low, high = 0, len(values) - 1
    while low <= high:
        mid = (low + high) // 2
        if values[mid] == target:
            return mid
        if values[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def age_category(age: int) -> str:
    if age < 0 or age > 125:
        return 'Invalid age'
    return 'Adult' if age >= 18 else 'Minor'


def average_marks(marks: list[int]):
    valid = [m for m in marks if 0 <= m <= 100]
    return sum(valid) / len(valid) if valid else 'No valid marks'


def pass_count(marks: list[int]) -> int:
    return sum(1 for m in marks if 0 <= m <= 100 and m >= 50)
