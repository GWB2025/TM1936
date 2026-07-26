"""The 16-way changeover-contact decoder tree of §4.3.

A single feed enters the root; each level of the tree is the changeover
(form C) springset of one register relay, steering the feed one way or the
other. The structure guarantees one-hot output with no rectifiers — the
property the tests prove by exhaustion.

The model is written exactly as the tree is wired: nested two-way steers,
not arithmetic. ``lines[i]`` is True iff decoded line ``i`` carries the feed,
where ``i`` = (Q3 Q2 Q1 S) read as binary — states step in twos, the read
symbol selects odd or even.
"""

from __future__ import annotations


def _steer(feed: bool, operated: bool) -> tuple[bool, bool]:
    """One changeover springset: feed leaves on (released, operated) side."""
    return (feed and not operated, feed and operated)


def decode(q1: bool, q2: bool, q3: bool, s: bool) -> list[bool]:
    """Steer the root feed through Q3, Q2, Q1 then S; return the 16 lines."""
    lines: list[bool] = []
    for branch_q3 in _steer(True, q3):
        for branch_q2 in _steer(branch_q3, q2):
            for branch_q1 in _steer(branch_q2, q1):
                lines.extend(_steer(branch_q1, s))
    return lines
