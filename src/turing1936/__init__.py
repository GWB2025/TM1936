"""A LEGO Turing machine with a 1936-technology relay controller.

Three models of one machine: behavioural (``core``), structural
(``relay``), and electrical (the ngspice decks under ``spice/``).
"""

from .core import (
    HALT,
    FiniteTape,
    Machine,
    MaxStepsExceeded,
    Move,
    Rule,
    Tape,
    TapeEndError,
    TransitionTable,
    UndefinedTransitionError,
)

__all__ = [
    "HALT",
    "FiniteTape",
    "Machine",
    "MaxStepsExceeded",
    "Move",
    "Rule",
    "Tape",
    "TapeEndError",
    "TransitionTable",
    "UndefinedTransitionError",
]
