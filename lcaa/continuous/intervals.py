"""Rational interval arithmetic; decimal strings are exact, floats are rejected."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import re


def rational(value) -> Fraction:
    if type(value) is int or isinstance(value, Fraction):
        return Fraction(value)
    if isinstance(value, str) and len(value) <= 160 and re.fullmatch(r"-?\d+(?:/\d+|\.\d+)?", value):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as error:
            raise ValueError("invalid rational") from error
    raise ValueError("use an integer or exact decimal/rational string, not a float or boolean")


@dataclass(frozen=True)
class Interval:
    lo: Fraction
    hi: Fraction

    def __post_init__(self):
        object.__setattr__(self, "lo", rational(self.lo))
        object.__setattr__(self, "hi", rational(self.hi))
        if self.lo > self.hi:
            raise ValueError("interval lower bound exceeds upper bound")

    @classmethod
    def parse(cls, value):
        if type(value) is not list or len(value) != 2:
            raise ValueError("an interval is a two-element array")
        return cls(*value)

    def to_list(self):
        return [str(self.lo), str(self.hi)]

    def contains(self, other):
        if isinstance(other, Interval):
            return self.lo <= other.lo and other.hi <= self.hi
        return self.lo <= rational(other) <= self.hi

    def __add__(self, other):
        if not isinstance(other, Interval):
            other = Interval(other, other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    def __mul__(self, other):
        if not isinstance(other, Interval):
            other = Interval(other, other)
        products = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Interval(min(products), max(products))

    def intersect(self, other):
        lower, upper = max(self.lo, other.lo), min(self.hi, other.hi)
        return None if lower > upper else Interval(lower, upper)

    @property
    def width(self):
        return self.hi - self.lo


def fields(value, expected, label):
    if type(value) is not dict or set(value) != set(expected):
        raise ValueError(f"{label} requires exactly {sorted(expected)}")
