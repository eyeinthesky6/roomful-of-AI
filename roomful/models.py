from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class RoomSpec:
    """The audience definition supplied by the user.

    Roomful intentionally does not silently rewrite these assumptions. A later
    counterfactual mode can challenge them explicitly.
    """

    idea: str
    customer: str
    city: str = ""
    age: str = ""
    income: str = ""
    extra: str = ""
    room_size: int = 6

    def to_dict(self) -> dict:
        return asdict(self)

    def demography(self) -> dict:
        """Return a small demographic specification for TinyTroupe."""

        data = {
            "target_customer": self.customer,
            "sample_size": self.room_size,
        }
        if self.city.strip():
            data["location"] = self.city.strip()
        if self.age.strip():
            data["age_range"] = self.age.strip()
        if self.income.strip():
            data["income_segment"] = self.income.strip()
        if self.extra.strip():
            data["additional_recruitment_criteria"] = self.extra.strip()
        return data
