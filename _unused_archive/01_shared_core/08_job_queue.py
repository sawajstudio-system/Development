class JobQueue:
    def __init__(self) -> None:
        self._items: list[dict] = []

    def push(self, item: dict) -> None:
        self._items.append(item)

    def pop(self) -> dict | None:
        return self._items.pop(0) if self._items else None
