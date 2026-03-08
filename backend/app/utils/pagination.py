from typing import TypeVar, List

T = TypeVar("T")


def paginate(items: List[T], page: int, limit: int) -> List[T]:
    offset = (page - 1) * limit
    return items[offset: offset + limit]
