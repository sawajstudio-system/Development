def is_unique_item(item_id: str, used_ids: set[str]) -> bool:
    return bool(item_id) and item_id not in used_ids
