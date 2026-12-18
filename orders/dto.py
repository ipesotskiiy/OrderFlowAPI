from typing import NamedTuple

from orders.models import UserBlock


class BlockDecision(NamedTuple):
    block_duration: UserBlock.Durations
    violations_ids: tuple[int, int, int]
