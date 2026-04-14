"""
sample_code.py — Demo file used to test the Code Review Agent.

This file intentionally contains several code-quality issues so that the
agent has something meaningful to report on:

  - Unused imports (sys, json)
  - Missing function docstrings
  - Deep nesting (DataProcessor.process)
  - Unused variable (unused_variable)
  - Poor variable names (poorly_named, a, b, c)
  - Missing return-type hints
  - Division by zero risk in calculate_average
"""

import os
import sys   # noqa: F401 — intentionally unused for demo
import json  # noqa: F401 — intentionally unused for demo
from datetime import datetime


def calculate_average(numbers):
    total = 0
    for n in numbers:
        total = total + n
    return total / len(numbers)   # Risk: ZeroDivisionError if list is empty


class DataProcessor:
    def __init__(self, data):
        self.data = data
        self.results = []

    def process(self):
        for item in self.data:
            if item > 0:
                if item < 100:
                    if item % 2 == 0:
                        self.results.append(item * 2)
                    else:
                        self.results.append(item * 3)
                else:
                    self.results.append(item)
        return self.results

    def get_stats(self):
        if len(self.results) == 0:
            return None
        avg = calculate_average(self.results)
        return {
            "count": len(self.results),
            "average": avg,
            "max": max(self.results),
            "generated_at": datetime.now().isoformat(),
        }


unused_variable = "this value is never read"   # F841


def poorly_named(x, y, z):
    a = x + y
    b = a * z
    c = b - x
    return c


if __name__ == "__main__":
    sample_data = [10, -5, 45, 200, 33, 88, 0, 72]
    processor = DataProcessor(sample_data)
    processor.process()
    stats = processor.get_stats()
    print(stats)
    print(f"Custom calc: {poorly_named(3, 4, 5)}")
