"""Goal-to-ladder engine (skeleton; implemented in W2).

Pure Python, no Django imports, so it is easy to unit-test and backtest.

Design rule: the engine is ad-blind. Its only rate input is the staff-curated
snapshot in 03_input/. It never reads ads.Offer or anything an advertiser entered.
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Goal:
    name: str
    amount: Decimal
    target_date: date
    flexibility_months: int = 0


@dataclass(frozen=True)
class Rung:
    goal: Goal
    instrument: str
    amount: Decimal
    maturity: date
    rate_pa: Decimal


def build_ladder(goals: list[Goal], rate_snapshot: list[dict]) -> list[Rung]:
    raise NotImplementedError("Ladder engine is built in W2.")
