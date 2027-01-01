"""Tests for the full access write operations: update, delete, and read by ID.

Most tests run offline. They mock the HTTP calls to the Amazing Marvin API.
The live tests at the bottom run against the real API. The live tests skip
when the environment has no full access token.
"""

import time
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest
import requests

from amazing_marvin_mcp.api import (
    MarvinAPIClient,
    MarvinFullAccessError,
    MarvinNotFoundError,
    build_setters,
)
from amazing_marvin_mcp.cache import DoneItemsCache
from amazing_marvin_mcp.config import Settings, get_settings
from amazing_marvin_mcp.tool_converter import create_action_response
from amazing_marvin_mcp.writes import (
    build_category_update_fields,
    build_project_update_fields,
    build_task_update_fields,
    delete_item_flow,
    update_item_flow,
    update_task_flow,
)


def fake_response(json_data=None, status_code=200):
    """Build a fake HTTP response for the mocked requests module."""
    response = MagicMock()
    response.status_code = status_code
    if json_data is None:
        response.content = b""
        response.json.return_value = {}
    else:
        response.content = b'{"data": 1}'
        response.json.return_value = json_data
    response.raise_for_status.return_value = None
    return response


class TestBuildSetters:
    """Tests for build_setters."""

    def test_makes_one_setter_per_field(self):
        setters = build_setters({"title": "New title"})
        keys = [s["key"] for s in setters]
        assert keys == ["title", "fieldUpdates.title", "updatedAt"]

    def test_values_written_exactly(self):
        setters = build_setters({"title": "New title", "done": False})
        values = {s["key"]: s["val"] for s in setters}
        assert values["title"] == "New title"
        assert values["done"] is False

    def test_field_updates_use_ms_timestamps(self):
        before = int(time.time() * 1000)
        setters = build_setters({"title": "x", "note": "y"})
        after = int(time.time() * 1000)
        stamps = [
            s["val"]
            for s in setters
            if s["key"].startswith("fieldUpdates.") or s["key"] == "updatedAt"
        ]
        assert all(before <= t <= after for t in stamps)

    def test_empty_fields_give_no_setters(self):
        assert build_setters({}) == []


class TestDocEndpoints:
    """Tests for the full access doc endpoints."""

    def test_get_doc_sends_token_and_id(self):
        client = MarvinAPIClient(api_key="key", full_access_token="full")
        with patch("amazing_marvin_mcp.api.requests.get") as mock_get:
            mock_get.return_value = fake_response({"_id": "t1", "title": "Task"})
            result = client.get_doc("t1")

        assert result == {"_id": "t1", "title": "Task"}
        args, kwargs = mock_get.call_args
        assert args[0] == "https://serv.amazingmarvin.com/api/doc"
        assert kwargs["headers"] == {"X-Full-Access-Token": "full"}
        assert kwargs["params"] == {"id": "t1"}

    def test_get_doc_raises_when_item_missing(self):
        client = MarvinAPIClient(api_key="key", full_access_token="full")
        with patch("amazing_marvin_mcp.api.requests.get") as mock_get:
            mock_get.return_value = fake_response(
                {"error": "not_found", "reason": "missing"}
            )
            with pytest.raises(MarvinNotFoundError, match="t1"):
                client.get_doc("t1")

    def test_update_task_sends_item_id_and_setters(self):
        client = MarvinAPIClient(api_key="key", full_access_token="full")
        with patch("amazing_marvin_mcp.api.requests.post") as mock_post:
            mock_post.return_value = fake_response({"_id": "t1", "title": "New"})
            result = client.update_task("t1", {"title": "New"})

        assert result["_id"] == "t1"
        args, kwargs = mock_post.call_args
        assert args[0] == "https://serv.amazingmarvin.com/api/doc/update"
        assert kwargs["headers"] == {"X-Full-Access-Token": "full"}
        payload = kwargs["json"]
        assert payload["itemId"] == "t1"
        keys = [s["key"] for s in payload["setters"]]
        assert "title" in keys
        assert "fieldUpdates.title" in keys
        assert "updatedAt" in keys

    def test_delete_task_sends_item_id(self):
        client = MarvinAPIClient(api_key="key", full_access_token="full")
        with patch("amazing_marvin_mcp.api.requests.post") as mock_post:
            mock_post.return_value = fake_response(None)
            result = client.delete_task("t1")

        assert result == {}
        args, kwargs = mock_post.call_args
        assert args[0] == "https://serv.amazingmarvin.com/api/doc/delete"
        assert kwargs["json"] == {"itemId": "t1"}

    def test_get_task_reads_any_doc(self):
        client = MarvinAPIClient(api_key="key", full_access_token="full")
        with patch("amazing_marvin_mcp.api.requests.get") as mock_get:
            mock_get.return_value = fake_response({"_id": "p1", "type": "project"})
            result = client.get_task("p1")

        assert result["type"] == "project"

    def test_no_token_raises_full_access_error(self):
        client = MarvinAPIClient(api_key="key")
        with pytest.raises(MarvinFullAccessError, match="full access token"):
            client.get_doc("t1")
        with pytest.raises(MarvinFullAccessError, match="full access token"):
            client.update_task("t1", {"title": "x"})
        with pytest.raises(MarvinFullAccessError, match="full access token"):
            client.delete_task("t1")
        with pytest.raises(MarvinFullAccessError, match="full access token"):
            client.get_task("t1")


class TestConfigSettings:
    """Tests for the new optional setting."""

    def test_token_defaults_to_none(self, monkeypatch):
        monkeypatch.setenv("AMAZING_MARVIN_API_KEY", "test-key")
        monkeypatch.delenv("AMAZING_MARVIN_FULL_ACCESS_TOKEN", raising=False)
        settings = Settings(_env_file=None)
        assert settings.amazing_marvin_full_access_token is None

    def test_token_from_env(self, monkeypatch):
        monkeypatch.setenv("AMAZING_MARVIN_API_KEY", "test-key")
        monkeypatch.setenv("AMAZING_MARVIN_FULL_ACCESS_TOKEN", "token-value")
        settings = Settings(_env_file=None)
        assert settings.amazing_marvin_full_access_token == "token-value"


class TestTaskFieldMapping:
    """Tests for build_task_update_fields."""

    def test_title_note_done_labels(self):
        fields = build_task_update_fields(
            title="New", note="text", done=False, label_ids=["a", "b"]
        )
        assert fields == {
            "title": "New",
            "note": "text",
            "done": False,
            "doneAt": None,
            "labelIds": ["a", "b"],
        }

    def test_done_true_raises_use_mark_task_done(self):
        with pytest.raises(ValueError, match="mark_task_done"):
            build_task_update_fields(done=True)

    def test_title_is_trimmed(self):
        fields = build_task_update_fields(title="  New title  ")
        assert fields["title"] == "New title"

    def test_empty_task_title_raises(self):
        with pytest.raises(ValueError, match="title"):
            build_task_update_fields(title="   ")

    def test_done_false_clears_done_at(self):
        fields = build_task_update_fields(done=False)
        assert fields["done"] is False
        assert fields["doneAt"] is None

    def test_priority_names_map_to_is_starred(self):
        assert build_task_update_fields(priority="p1")["isStarred"] == 3
        assert build_task_update_fields(priority="p2")["isStarred"] == 2
        assert build_task_update_fields(priority="p3")["isStarred"] == 1
        assert build_task_update_fields(priority="low")["isStarred"] == -1
        assert build_task_update_fields(priority="none")["isStarred"] == 0

    def test_priority_numbers_pass_through(self):
        assert build_task_update_fields(priority=3)["isStarred"] == 3
        assert build_task_update_fields(priority=-1)["isStarred"] == -1

    def test_priority_out_of_range_raises(self):
        with pytest.raises(ValueError, match="priority"):
            build_task_update_fields(priority=5)

    def test_priority_wrong_name_raises(self):
        with pytest.raises(ValueError, match="priority"):
            build_task_update_fields(priority="urgent")

    def test_due_date_none_clears(self):
        assert build_task_update_fields(due_date="none")["dueDate"] is None

    def test_due_date_bad_format_raises(self):
        with pytest.raises(ValueError, match="YYYY-MM-DD"):
            build_task_update_fields(due_date="31-12-2026")

    def test_impossible_month_raises(self):
        with pytest.raises(ValueError, match="real date"):
            build_task_update_fields(due_date="2026-13-45")

    def test_impossible_day_raises(self):
        with pytest.raises(ValueError, match="real date"):
            build_task_update_fields(due_date="2027-02-30")

    def test_leap_day_passes(self):
        fields = build_task_update_fields(due_date="2028-02-29")
        assert fields["dueDate"] == "2028-02-29"

    def test_year_out_of_range_raises(self):
        with pytest.raises(ValueError, match="year"):
            build_task_update_fields(due_date="1899-12-31")

    def test_scheduled_date_unassigned(self):
        fields = build_task_update_fields(scheduled_date="unassigned")
        assert fields["day"] == "unassigned"

    def test_scheduled_date_none_maps_to_unassigned(self):
        fields = build_task_update_fields(scheduled_date="none")
        assert fields["day"] == "unassigned"

    def test_parent_id_moves_item(self):
        fields = build_task_update_fields(parent_id="p2id")
        assert fields["parentId"] == "p2id"

    def test_no_fields_raises(self):
        with pytest.raises(ValueError, match="at least one field"):
            build_task_update_fields()

    def test_additional_fields_merge(self):
        fields = build_task_update_fields(
            title="New", additional_fields={"isFrogged": 1}
        )
        assert fields == {"title": "New", "isFrogged": 1}


class TestProjectFieldMapping:
    """Tests for build_project_update_fields."""

    def test_project_fields(self):
        fields = build_project_update_fields(
            title="New", priority="high", due_date="2026-12-31", done=True
        )
        assert fields["title"] == "New"
        assert fields["priority"] == "high"
        assert fields["dueDate"] == "2026-12-31"
        assert fields["done"] is True
        assert isinstance(fields["doneAt"], int)

    def test_project_done_false_clears_done_at(self):
        fields = build_project_update_fields(done=False)
        assert fields["done"] is False
        assert fields["doneAt"] is None

    def test_empty_project_title_raises(self):
        with pytest.raises(ValueError, match="title"):
            build_project_update_fields(title="")

    def test_priority_none_clears(self):
        fields = build_project_update_fields(priority="none")
        assert fields["priority"] is None

    def test_priority_wrong_value_raises(self):
        with pytest.raises(ValueError, match="low, mid, high"):
            build_project_update_fields(priority="p1")

    def test_scheduled_date(self):
        fields = build_project_update_fields(scheduled_date="2027-01-04")
        assert fields["day"] == "2027-01-04"

    def test_no_fields_raises(self):
        with pytest.raises(ValueError, match="at least one field"):
            build_project_update_fields()


class TestCategoryFieldMapping:
    """Tests for build_category_update_fields."""

    def test_category_fields(self):
        fields = build_category_update_fields(
            title="New", color="#aabbcc", icon="cxicons8-star", parent_id="root"
        )
        assert fields == {
            "title": "New",
            "color": "#aabbcc",
            "icon": "cxicons8-star",
            "parentId": "root",
        }

    def test_empty_category_title_raises(self):
        with pytest.raises(ValueError, match="title"):
            build_category_update_fields(title="  ")

    def test_wrong_color_raises(self):
        with pytest.raises(ValueError, match="#rrggbb"):
            build_category_update_fields(color="red")

    def test_wrong_color_length_raises(self):
        with pytest.raises(ValueError, match="#rrggbb"):
            build_category_update_fields(color="#aabbccdd")

    def test_note_and_parent(self):
        fields = build_category_update_fields(note="text", parent_id="cat2")
        assert fields == {"note": "text", "parentId": "cat2"}


class TestDeleteItemFlow:
    """Tests for delete_item_flow."""

    def make_client(self, snapshot=None, children=None, children_fail=False):
        client = MagicMock(spec=MarvinAPIClient)
        client.get_task.return_value = snapshot or {"_id": "t1", "title": "Task"}
        if children_fail:
            client.get_children.side_effect = requests.exceptions.HTTPError(
                "children endpoint not available"
            )
        else:
            client.get_children.return_value = children or []
        client.delete_doc.return_value = {}
        return client

    def test_delete_keeps_snapshot(self):
        client = self.make_client(
            snapshot={"_id": "t1", "title": "Task", "type": "project"}
        )
        with patch("amazing_marvin_mcp.writes.done_items_cache") as mock_cache:
            result = delete_item_flow(client, "t1")

        assert result["deleted"] is True
        assert result["deleted_item"]["title"] == "Task"
        client.delete_doc.assert_called_once_with("t1")
        mock_cache.clear.assert_called_once()

    def test_delete_counts_children(self):
        client = self.make_client(children=[{"_id": "c1"}, {"_id": "c2"}])
        with patch("amazing_marvin_mcp.writes.done_items_cache"):
            result = delete_item_flow(client, "t1")

        assert result["child_count"] == 2

    def test_delete_survives_children_error(self):
        client = self.make_client(children_fail=True)
        with patch("amazing_marvin_mcp.writes.done_items_cache"):
            result = delete_item_flow(client, "t1")

        assert result["child_count"] is None
        client.delete_doc.assert_called_once()

    def test_delete_refuses_open_children_when_required(self):
        client = self.make_client(
            snapshot={"_id": "p1", "title": "Site", "type": "project"},
            children=[
                {"_id": "c1", "title": "Task A"},
                {"_id": "c2", "title": "Task B"},
            ],
        )
        with patch("amazing_marvin_mcp.writes.done_items_cache") as mock_cache:
            result = delete_item_flow(client, "p1", require_empty=True)

        assert result["deleted"] is False
        assert result["reason"] == "has_open_children"
        assert result["child_count"] == 2
        assert [c["title"] for c in result["children"]] == ["Task A", "Task B"]
        client.delete_doc.assert_not_called()
        mock_cache.clear.assert_not_called()

    def test_delete_allowed_when_required_and_empty(self):
        client = self.make_client(
            snapshot={"_id": "p1", "title": "Empty", "type": "project"}
        )
        with patch("amazing_marvin_mcp.writes.done_items_cache") as mock_cache:
            result = delete_item_flow(client, "p1", require_empty=True)

        assert result["deleted"] is True
        client.delete_doc.assert_called_once_with("p1")
        mock_cache.clear.assert_called_once()

    def test_delete_refuses_when_child_check_fails_and_required(self):
        client = self.make_client(children_fail=True)
        with patch("amazing_marvin_mcp.writes.done_items_cache") as mock_cache:
            result = delete_item_flow(client, "t1", require_empty=True)

        assert result["deleted"] is False
        assert result["reason"] == "child_check_failed"
        client.delete_doc.assert_not_called()
        mock_cache.clear.assert_not_called()

    def test_delete_missing_item_raises(self):
        client = self.make_client()
        client.get_task.side_effect = MarvinNotFoundError("no such item")
        with pytest.raises(MarvinNotFoundError):
            delete_item_flow(client, "t1")
        client.delete_doc.assert_not_called()


class TestUpdateFlows:
    """Tests for update_task_flow and update_item_flow."""

    def test_update_task_flow_clears_cache(self):
        client = MagicMock(spec=MarvinAPIClient)
        client.update_task.return_value = {"_id": "t1", "title": "New"}
        with patch("amazing_marvin_mcp.writes.done_items_cache") as mock_cache:
            result = update_task_flow(client, "t1", {"title": "New"})

        client.update_task.assert_called_once_with("t1", {"title": "New"})
        mock_cache.clear.assert_called_once()
        assert result == {"_id": "t1", "title": "New"}

    def test_update_item_flow_builds_setters(self):
        client = MagicMock(spec=MarvinAPIClient)
        client.update_doc.return_value = {"_id": "p1", "title": "New"}
        setters = [{"key": "title", "val": "New"}]
        with (
            patch("amazing_marvin_mcp.writes.done_items_cache"),
            patch(
                "amazing_marvin_mcp.writes.build_setters", return_value=setters
            ) as mock_bs,
        ):
            result = update_item_flow(client, "p1", {"title": "New"})

        mock_bs.assert_called_once_with({"title": "New"})
        client.update_doc.assert_called_once_with("p1", setters)
        assert result == {"_id": "p1", "title": "New"}


class TestCacheClear:
    """Tests for the cache clear method."""

    def test_clear_removes_all_entries(self):
        cache = DoneItemsCache()
        cache._cache["2026-12-01"] = [{"_id": "x"}]
        cache._expiry["2026-12-01"] = datetime.now()
        cache.clear()
        assert cache.get_stats() == {"cached_dates": 0, "total_cached_items": 0}


class TestActionResponse:
    """Tests for create_action_response."""

    def test_success_fields(self):
        response = create_action_response(
            data={"deleted": True},
            summary_text="Deleted the task.",
            api_endpoint="/doc/delete",
            api_calls_made=3,
        )
        assert response.success is True
        assert response.summary.status == "success"
        assert response.summary.action_completed == "action_completed"
        assert response.metadata.count == 1
        assert response.debug is None

    def test_declined_fields(self):
        response = create_action_response(
            data={"deleted": False},
            summary_text="Task not deleted.",
            api_endpoint="/doc/delete",
            success=False,
            api_calls_made=0,
        )
        assert response.success is False
        assert response.summary.status == "error"
        assert response.summary.action_completed == "action_declined"


@pytest.fixture
def full_access_client():
    """Create an API client with the full access token. Skip when no token is set."""
    try:
        settings = get_settings()
    except Exception:
        pytest.skip("Configuration error - cannot create API client")
    if not settings.amazing_marvin_full_access_token:
        pytest.skip("No full access token available for testing")
    return MarvinAPIClient(
        api_key=settings.amazing_marvin_api_key,
        full_access_token=settings.amazing_marvin_full_access_token,
    )


class TestLiveUpdateDelete:
    """Live tests against the real API. These tests need real credentials."""

    def test_task_update_delete_cycle(self, full_access_client):
        """Create, update, read, and delete a task."""
        created = full_access_client.create_task(
            {"title": "[TEST] update delete cycle"}
        )
        task_id = created["_id"]

        updated = full_access_client.update_task(task_id, {"title": "[TEST] updated"})
        assert updated["title"] == "[TEST] updated"

        doc = full_access_client.get_doc(task_id)
        assert doc["_id"] == task_id

        full_access_client.delete_task(task_id)
        with pytest.raises(MarvinNotFoundError):
            full_access_client.get_doc(task_id)

    def test_project_update_delete_cycle(self, full_access_client):
        """Create, update, and delete a project."""
        created = full_access_client.create_project(
            {"title": "[TEST] update delete project", "type": "project"}
        )
        project_id = created["_id"]

        updated = full_access_client.update_doc(
            project_id, build_setters({"title": "[TEST] renamed project"})
        )
        assert updated["title"] == "[TEST] renamed project"

        full_access_client.delete_doc(project_id)
        with pytest.raises((MarvinNotFoundError, requests.exceptions.HTTPError)):
            full_access_client.get_doc(project_id)
