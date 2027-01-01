"""Write operations for tasks, projects, and categories.

These functions use the full access API. The token
AMAZING_MARVIN_FULL_ACCESS_TOKEN must be set for these functions to work.
"""

import logging
import re
import time
from datetime import datetime
from typing import Any

from .api import MarvinAPIClient, build_setters
from .cache import done_items_cache

logger = logging.getLogger(__name__)

# Task priorities map to the isStarred number:
# 3 = P1 (red), 2 = P2 (orange), 1 = P3 (yellow), -1 = Low priority, 0 = no priority.
TASK_PRIORITY_NAMES = {"p1": 3, "p2": 2, "p3": 1, "low": -1, "none": 0}

# Project priorities use these string values. A project "low" is P3 (yellow).
# Marvin stores a project without priority as null. The value None clears it.
PROJECT_PRIORITY_NAMES: dict[str, str | None] = {
    "low": "low",
    "mid": "mid",
    "high": "high",
    "none": None,
}

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
COLOR_PATTERN = re.compile(r"^#[0-9a-fA-F]{6}$")

# Marvin writes each value exactly as given. The tools check the dates,
# so the year stays in a sane range.
MIN_YEAR = 2000
MAX_YEAR = 2100


def _check_date(value: str, field_name: str) -> str:
    """Check that a value is a real date in the format YYYY-MM-DD.

    The pattern check catches wrong shapes. The datetime check catches
    impossible dates, for example 2026-02-30. The year check keeps the
    date in a sane range.

    Raises:
        ValueError: When the value is not a real date in the range
    """
    value = value.strip()
    if not DATE_PATTERN.match(value):
        raise ValueError(
            f"Wrong format for {field_name}: '{value}'. Use the format YYYY-MM-DD."
        )
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ValueError(
            f"'{value}' is not a real date. Check the {field_name} value."
        ) from None
    if not MIN_YEAR <= parsed.year <= MAX_YEAR:
        raise ValueError(
            f"Wrong year for {field_name}: '{value}'. "
            f"Use a year from {MIN_YEAR} to {MAX_YEAR}."
        )
    return value


def _check_title(title: str) -> str:
    """Check that a title is not empty.

    The function removes spaces at the start and at the end.

    Raises:
        ValueError: When the title is empty
    """
    title = title.strip()
    if not title:
        raise ValueError("The title cannot be empty.")
    return title


def _add_date_fields(
    fields: dict[str, Any], due_date: str | None, scheduled_date: str | None
) -> None:
    """Add dueDate and day to the fields dict. Check the format of each value.

    Use "none" to remove a due date. Use "unassigned" or "none" to
    unschedule an item.
    """
    if due_date is not None:
        value = due_date.strip()
        if value.lower() == "none":
            fields["dueDate"] = None
        else:
            fields["dueDate"] = _check_date(value, "due_date")
    if scheduled_date is not None:
        value = scheduled_date.strip()
        if value.lower() in ("none", "unassigned"):
            fields["day"] = "unassigned"
        else:
            fields["day"] = _check_date(value, "scheduled_date")


def _task_priority_value(priority: str | int) -> int:
    """Change a task priority to the isStarred number that Marvin uses.

    Raises:
        ValueError: When the priority has a wrong value
    """
    if isinstance(priority, bool):
        # ValueError keeps the friendly tool-level message for bad user input.
        raise ValueError(  # noqa: TRY004
            "Wrong priority. Use p1, p2, p3, low, none, or a number from -1 to 3."
        )
    if isinstance(priority, int):
        if -1 <= priority <= 3:
            return priority
        raise ValueError("Wrong priority number. Use a value from -1 to 3.")
    name = priority.strip().lower()
    if name in TASK_PRIORITY_NAMES:
        return TASK_PRIORITY_NAMES[name]
    raise ValueError(
        f"Wrong priority: '{priority}'. Use p1, p2, p3, low, none, or a number from -1 to 3."
    )


def _project_priority_value(priority: str) -> str | None:
    """Change a project priority to the value that Marvin uses.

    Marvin stores a project priority as a string. A project without a
    priority stores null. The value None clears the priority.

    Raises:
        ValueError: When the priority has a wrong value
    """
    name = priority.strip().lower()
    if name in PROJECT_PRIORITY_NAMES:
        return PROJECT_PRIORITY_NAMES[name]
    raise ValueError(f"Wrong priority: '{priority}'. Use low, mid, high, or none.")


def build_task_update_fields(
    title: str | None = None,
    note: str | None = None,
    due_date: str | None = None,
    scheduled_date: str | None = None,
    parent_id: str | None = None,
    priority: str | int | None = None,
    done: bool | None = None,
    label_ids: list[str] | None = None,
    additional_fields: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the fields for a task update. Give only the fields that change.

    The function checks each value and raises ValueError when a value has a
    wrong format.

    Raises:
        ValueError: When no field is given, or when a value has a wrong format
    """
    fields: dict[str, Any] = {}

    if title is not None:
        fields["title"] = _check_title(title)
    if note is not None:
        fields["note"] = note
    _add_date_fields(fields, due_date, scheduled_date)
    if parent_id is not None:
        fields["parentId"] = parent_id.strip()
    if priority is not None:
        fields["isStarred"] = _task_priority_value(priority)
    if done is not None:
        # Completing a task needs mark_task_done. A plain done write does
        # not create the next task of a repeating task. Allow done=false
        # only, to un-complete a task.
        if done:
            raise ValueError(
                "Use mark_task_done to complete a task. "
                "Set done=false only to un-complete a task."
            )
        fields["done"] = False
        fields["doneAt"] = None
    if label_ids is not None:
        fields["labelIds"] = label_ids
    if additional_fields:
        fields.update(additional_fields)

    if not fields:
        raise ValueError("No fields given. Give at least one field to update.")

    return fields


def build_project_update_fields(
    title: str | None = None,
    note: str | None = None,
    priority: str | None = None,
    due_date: str | None = None,
    scheduled_date: str | None = None,
    parent_id: str | None = None,
    done: bool | None = None,
    additional_fields: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the fields for a project update. Give only the fields that change.

    A category has no priority, due date, or schedule date. Use
    build_category_update_fields for categories.

    Raises:
        ValueError: When no field is given, or when a value has a wrong format
    """
    fields: dict[str, Any] = {}

    if title is not None:
        fields["title"] = _check_title(title)
    if note is not None:
        fields["note"] = note
    if priority is not None:
        fields["priority"] = _project_priority_value(priority)
    _add_date_fields(fields, due_date, scheduled_date)
    if parent_id is not None:
        fields["parentId"] = parent_id.strip()
    if done is not None:
        # Marvin reads the done state from done and doneAt together. Set
        # doneAt when the item becomes done. Clear doneAt when the item
        # becomes open again.
        fields["done"] = done
        fields["doneAt"] = int(time.time() * 1000) if done else None
    if additional_fields:
        fields.update(additional_fields)

    if not fields:
        raise ValueError("No fields given. Give at least one field to update.")

    return fields


def build_category_update_fields(
    title: str | None = None,
    note: str | None = None,
    color: str | None = None,
    icon: str | None = None,
    parent_id: str | None = None,
    additional_fields: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the fields for a category update. Give only the fields that change.

    A project can have a priority, a due date, and a schedule date. Use
    build_project_update_fields for projects.

    Raises:
        ValueError: When no field is given, or when a value has a wrong format
    """
    fields: dict[str, Any] = {}

    if title is not None:
        fields["title"] = _check_title(title)
    if note is not None:
        fields["note"] = note
    if color is not None:
        value = color.strip()
        if not COLOR_PATTERN.match(value):
            raise ValueError(f"Wrong color: '{color}'. Use the format #rrggbb.")
        fields["color"] = value
    if icon is not None:
        fields["icon"] = icon
    if parent_id is not None:
        fields["parentId"] = parent_id.strip()
    if additional_fields:
        fields.update(additional_fields)

    if not fields:
        raise ValueError("No fields given. Give at least one field to update.")

    return fields


def update_task_flow(
    api_client: MarvinAPIClient, task_id: str, fields: dict[str, Any]
) -> dict:
    """Update a task and clear the completed-items cache.

    Raises:
        MarvinFullAccessError: When no full access token is set
    """
    updated = api_client.update_task(task_id, fields)
    done_items_cache.clear()
    return updated


def update_item_flow(
    api_client: MarvinAPIClient, item_id: str, fields: dict[str, Any]
) -> dict:
    """Update a project or a category and clear the completed-items cache.

    Raises:
        MarvinFullAccessError: When no full access token is set
    """
    updated = api_client.update_doc(item_id, build_setters(fields))
    done_items_cache.clear()
    return updated


def delete_item_flow(
    api_client: MarvinAPIClient, item_id: str, require_empty: bool = False
) -> dict[str, Any]:
    """Delete an item and keep a copy of the item data.

    Marvin has no Trash for API deletes. This function first reads the item
    and counts the child items. The result holds a copy of the item data and
    the child count. Child items lose their parent. They move to the Inbox
    when Marvin opens.

    Set require_empty to True for projects and categories. The function
    then refuses the delete while open child items exist. It also refuses
    when the child count cannot be read. Tasks keep the default behavior:
    the function deletes the task, and the subtasks move to the Inbox.

    Raises:
        MarvinNotFoundError: When Marvin has no item with this ID
        MarvinFullAccessError: When no full access token is set

    Returns:
        A dict with the delete result. The key "deleted" is False when
        the function refused the delete
    """
    snapshot = api_client.get_task(item_id)

    child_count: int | None = None
    children: list[dict] = []
    try:
        children = api_client.get_children(item_id)
        child_count = len(children)
    except Exception:
        # The children endpoint is experimental. A failed check does not
        # count as an empty item.
        logger.debug("Could not count the children of %s", item_id)

    if require_empty:
        if child_count is None:
            return {
                "deleted": False,
                "item_id": item_id,
                "item_type": snapshot.get("type"),
                "reason": "child_check_failed",
                "message": (
                    "The tool could not read the child items of this item. "
                    "The delete did not run."
                ),
            }
        if child_count > 0:
            child_items = [
                {"_id": c.get("_id"), "title": c.get("title"), "type": c.get("type")}
                for c in children
            ]
            return {
                "deleted": False,
                "item_id": item_id,
                "item_type": snapshot.get("type"),
                "reason": "has_open_children",
                "child_count": child_count,
                "children": child_items,
                "message": (
                    f"This item has {child_count} open child items. "
                    "Complete, move, or delete the child items first. "
                    "Then delete again."
                ),
            }

    api_client.delete_doc(item_id)

    done_items_cache.clear()

    return {
        "deleted": True,
        "item_id": item_id,
        "item_type": snapshot.get("type"),
        "deleted_item": snapshot,
        "child_count": child_count,
    }
