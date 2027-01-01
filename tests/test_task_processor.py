"""Unit tests for task processing and reference resolution.

These tests need no Marvin API access: a fake client serves canned
/categories and /labels responses, and the item lists are plain dicts.

Regression tests for issue #13: a task's parentId can point to a
sub-project that only the item list contains, or to another task, and
neither resolved before. The lookup now enriches from the item list and
exposes the ancestor chain as category_path.
"""

from amazing_marvin_mcp.api import MarvinAPIClient
from amazing_marvin_mcp.response_models import Reference
from amazing_marvin_mcp.task_processor import (
    create_lookup_maps,
    enrich_lookup_maps_from_items,
    process_tasks,
    resolve_category_path,
)

CATEGORY_ROOT = "cat-root"
CATEGORY_WORK = "cat-work"
PROJECT_SITE = "proj-site"
PROJECT_SUBPAGE = "proj-subpage"
TASK_PARENT = "task-parent"
LABEL_URGENT = "label-urgent"

CATEGORIES = [
    {"_id": CATEGORY_ROOT, "title": "Life area", "type": "category"},
    {
        "_id": CATEGORY_WORK,
        "title": "Work",
        "type": "category",
        "parentId": CATEGORY_ROOT,
    },
    {
        "_id": PROJECT_SITE,
        "title": "Website",
        "type": "project",
        "parentId": CATEGORY_WORK,
    },
]
LABELS = [{"_id": LABEL_URGENT, "title": "urgent"}]

RAW_ITEMS = [
    # A sub-project that /categories does not return (issue #13)
    {
        "_id": PROJECT_SUBPAGE,
        "title": "Sub-page",
        "db": "Projects",
        "type": "project",
        "parentId": PROJECT_SITE,
    },
    # A parent task with its own parent project
    {
        "_id": TASK_PARENT,
        "title": "Parent task",
        "db": "Tasks",
        "parentId": PROJECT_SITE,
    },
    # A task directly in the sub-project
    {"_id": "task-1", "title": "Fix nav", "db": "Tasks", "parentId": PROJECT_SUBPAGE},
    # A subtask of a task
    {"_id": "task-2", "title": "Draft copy", "db": "Tasks", "parentId": TASK_PARENT},
    # A task directly in a known project
    {
        "_id": "task-3",
        "title": "Review site",
        "db": "Tasks",
        "parentId": PROJECT_SITE,
        "labelIds": [LABEL_URGENT],
    },
]


class FakeAPIClient(MarvinAPIClient):
    """A MarvinAPIClient with canned responses and no network access."""

    def __init__(self, categories=None, labels=None):
        super().__init__(api_key="test-key")
        self.categories = CATEGORIES if categories is None else categories
        self.labels = LABELS if labels is None else labels
        self.calls = []

    def get_categories(self):
        self.calls.append("categories")
        return self.categories

    def get_projects(self):
        self.calls.append("projects")
        return [c for c in self.categories if c.get("type") == "project"]

    def get_labels(self):
        self.calls.append("labels")
        return self.labels


def process_items(items):
    """Process items with the fake client and return clean tasks by ID."""
    tasks, _warnings = process_tasks(FakeAPIClient(), items)
    return {t.task_id: t for t in tasks}


class TestParentResolution:
    def test_subproject_from_item_list_resolves(self):
        tasks = process_items(RAW_ITEMS)
        task = tasks["task-1"]
        assert task.parent == Reference(item_id=PROJECT_SUBPAGE, name="Sub-page")
        assert task.project == Reference(item_id=PROJECT_SUBPAGE, name="Sub-page")

    def test_parent_task_resolves(self):
        tasks = process_items(RAW_ITEMS)
        task = tasks["task-2"]
        assert task.parent == Reference(item_id=TASK_PARENT, name="Parent task")
        # A task is never a "project"
        assert task.project is None

    def test_known_project_still_resolves(self):
        tasks = process_items(RAW_ITEMS)
        task = tasks["task-3"]
        assert task.parent == Reference(item_id=PROJECT_SITE, name="Website")
        assert task.project == Reference(item_id=PROJECT_SITE, name="Website")
        assert task.labels == [Reference(item_id=LABEL_URGENT, name="urgent")]

    def test_unresolvable_parent_stays_none(self):
        tasks = process_items(
            [
                {
                    "_id": "task-ghost",
                    "title": "Ghost parent",
                    "db": "Tasks",
                    "parentId": "ghost",
                }
            ]
        )
        task = tasks["task-ghost"]
        assert task.parent is None
        assert task.project is None
        assert task.category_path is None

    def test_task_without_parent(self):
        tasks = process_items([{"_id": "task-inbox", "title": "Inbox", "db": "Tasks"}])
        task = tasks["task-inbox"]
        assert task.parent is None
        assert task.category_path is None


class TestCategoryPath:
    def test_walks_to_root(self):
        tasks = process_items(RAW_ITEMS)
        assert tasks["task-3"].category_path == "Life area > Work > Website"

    def test_includes_subproject(self):
        tasks = process_items(RAW_ITEMS)
        assert tasks["task-1"].category_path == (
            "Life area > Work > Website > Sub-page"
        )

    def test_includes_parent_task(self):
        tasks = process_items(RAW_ITEMS)
        assert tasks["task-2"].category_path == (
            "Life area > Work > Website > Parent task"
        )

    def test_stops_at_unknown_root(self):
        # The reporter's case: the top-most parent is outside /categories
        lookup = create_lookup_maps(
            FakeAPIClient(
                categories=[
                    {
                        "_id": "cat-child",
                        "title": "Child",
                        "type": "category",
                        "parentId": "cat-unknown-root",
                    }
                ]
            )
        )
        assert resolve_category_path("cat-unknown-root", lookup) is None
        assert resolve_category_path("cat-child", lookup) == "Child"

    def test_cycle_terminates(self):
        lookup = create_lookup_maps(
            FakeAPIClient(
                categories=[
                    {"_id": "c1", "title": "One", "type": "category", "parentId": "c2"},
                    {"_id": "c2", "title": "Two", "type": "category", "parentId": "c1"},
                ]
            )
        )
        assert resolve_category_path("c1", lookup) == "Two > One"

    def test_root_and_unassigned_sentinels(self):
        lookup = create_lookup_maps(FakeAPIClient())
        assert resolve_category_path(None, lookup) is None
        assert resolve_category_path("root", lookup) is None
        assert resolve_category_path("unassigned", lookup) is None


class TestEnrichment:
    def test_existing_entries_win(self):
        lookup = create_lookup_maps(FakeAPIClient())
        items = [
            {
                "_id": PROJECT_SITE,
                "title": "Renamed in item",
                "db": "Projects",
                "type": "project",
            }
        ]
        enrich_lookup_maps_from_items(lookup, items)
        assert lookup["projects"][PROJECT_SITE] == "Website"

    def test_tasks_do_not_become_projects(self):
        lookup = create_lookup_maps(FakeAPIClient())
        items = [{"_id": "a-task", "title": "A task", "db": "Tasks"}]
        enrich_lookup_maps_from_items(lookup, items)
        assert lookup["parents"]["a-task"] == "A task"
        assert "a-task" not in lookup["projects"]


class TestAPICallEfficiency:
    def test_single_categories_call(self):
        client = FakeAPIClient()
        create_lookup_maps(client)
        # /categories feeds both the categories map and the projects map
        assert client.calls.count("categories") == 1
        assert "projects" not in client.calls


class TestRobustness:
    def test_broken_catalog_still_processes_items(self):
        class BrokenClient(FakeAPIClient):
            def get_categories(self):
                raise RuntimeError("Marvin API down")

        tasks, _warnings = process_tasks(
            BrokenClient(), [dict(item) for item in RAW_ITEMS]
        )
        by_id = {t.task_id: t for t in tasks}
        # The lookup maps are empty, but the item list still resolves
        assert by_id["task-1"].parent == Reference(
            item_id=PROJECT_SUBPAGE, name="Sub-page"
        )
        assert by_id["task-1"].category_path == "Sub-page"
