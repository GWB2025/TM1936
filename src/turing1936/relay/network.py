"""Structural relay model: boolean relays with a synchronous settle loop.

A ``Circuit`` holds named inputs (cam contacts, buttons) and named relays,
each with a coil expression over contact states. Settling applies one relay
delay per tick, synchronously; a network with no fixed point (a genuine
relay race, like a single-phase register update) raises ``OscillationError``
— which is precisely the property the two-phase transfer tests exploit.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping

Signals = Mapping[str, bool]
Expr = Callable[[Signals], bool]


class OscillationError(RuntimeError):
    """The network has no stable state: contacts are chattering."""


def no(name: str) -> Expr:
    """A make (normally-open, form A) contact on relay or input ``name``."""
    return lambda signals: bool(signals[name])


def nc(name: str) -> Expr:
    """A break (normally-closed, form B) contact on relay or input ``name``."""
    return lambda signals: not signals[name]


def series(*contacts: Expr) -> Expr:
    """Contacts in series conduct only if all are closed (AND)."""
    return lambda signals: all(contact(signals) for contact in contacts)


def parallel(*contacts: Expr) -> Expr:
    """Contacts in parallel conduct if any is closed (OR)."""
    return lambda signals: any(contact(signals) for contact in contacts)


class Circuit:
    """A network of relays and inputs, settled synchronously."""

    def __init__(self) -> None:
        self._coils: dict[str, Expr] = {}
        self._state: dict[str, bool] = {}
        self._inputs: set[str] = set()

    def add_input(self, name: str, value: bool = False) -> None:
        """Declare an externally driven contact (cam beat, button, feeler)."""
        self._check_new(name)
        self._inputs.add(name)
        self._state[name] = value

    def add_relay(self, name: str, coil: Expr) -> None:
        """Declare a relay whose coil is energised when ``coil`` conducts."""
        self._check_new(name)
        self._coils[name] = coil
        self._state[name] = False

    def set_inputs(self, **values: bool) -> None:
        """Drive one or more declared inputs."""
        for name, value in values.items():
            if name not in self._inputs:
                raise KeyError(f"{name!r} is not an input")
            self._state[name] = value

    def is_operated(self, name: str) -> bool:
        """True if relay (or input) ``name`` is currently operated."""
        return self._state[name]

    def settle(self, max_ticks: int = 64) -> int:
        """Advance one relay delay at a time until stable; return tick count.

        Raises ``OscillationError`` if no fixed point is found in
        ``max_ticks`` ticks.
        """
        for tick in range(max_ticks):
            snapshot = dict(self._state)
            changed = False
            for name, coil in self._coils.items():
                new = bool(coil(snapshot))
                if new != self._state[name]:
                    self._state[name] = new
                    changed = True
            if not changed:
                return tick
        raise OscillationError(
            f"no stable state within {max_ticks} relay delays"
        )

    def _check_new(self, name: str) -> None:
        if name in self._state:
            raise ValueError(f"{name!r} already declared")
