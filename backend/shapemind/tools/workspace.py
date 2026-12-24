class Workspace:
    """Stores the objects the tools create, under short ids like T1, T2."""

    def __init__(self) -> None:
        self._objects: dict[str, object] = {}
        self._counters: dict[str, int] = {}
        self.unplaced: set[str] = set()  # rectangles built without a position

    def add(self, prefix: str, obj: object) -> str:
        """Store obj and return its new id, e.g. add("T", triangle) → "T1"."""
        counter = self._counters.get(prefix, 0) + 1
        self._counters[prefix] = counter
        new_id = f"{prefix}{counter}"
        self._objects[new_id] = obj
        return new_id

    def get(self, obj_id: str) -> object | None:
        """The object with this id, or None if there is none."""
        return self._objects.get(obj_id)

    def ids(self) -> list[str]:
        """All ids stored so far, e.g. ["T1", "T2"]."""
        return list(self._objects)
