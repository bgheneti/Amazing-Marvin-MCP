import logging
import time
from typing import Any

import requests

from .config import get_settings

logger = logging.getLogger(__name__)


class MarvinFullAccessError(Exception):
    """Raised when an operation needs a full access token, but the token is not set."""


class MarvinNotFoundError(Exception):
    """Raised when Marvin has no item with the given ID."""


def build_setters(fields: dict[str, Any]) -> list[dict[str, Any]]:
    """Build the setters for the /doc/update endpoint.

    Marvin needs one setter per field. Each setter has a "key" and a "val".
    This function also writes "fieldUpdates.<field>" and "updatedAt" with
    the current time. Marvin uses these fields for conflict resolution and
    for correct display.

    Args:
        fields: The fields to set. Marvin writes each value exactly as given

    Returns:
        The setters for the /doc/update endpoint. The list is empty when
        the fields dict is empty
    """
    now_ms = int(time.time() * 1000)
    setters: list[dict[str, Any]] = []
    for key, val in fields.items():
        setters.append({"key": key, "val": val})
        setters.append({"key": f"fieldUpdates.{key}", "val": now_ms})
    if fields:
        setters.append({"key": "updatedAt", "val": now_ms})
    return setters


def create_api_client() -> "MarvinAPIClient":
    """Create API client with settings."""
    settings = get_settings()
    return MarvinAPIClient(
        api_key=settings.amazing_marvin_api_key,
        full_access_token=settings.amazing_marvin_full_access_token,
    )


class MarvinAPIClient:
    """API client for Amazing Marvin"""

    def __init__(self, api_key: str, full_access_token: str | None = None):
        """
        Initialize the API client with the API key.

        Args:
            api_key: Amazing Marvin API key
            full_access_token: Amazing Marvin full access token. The edit,
                delete, and read-by-ID operations need this token
        """
        self.api_key = api_key
        self.full_access_token = full_access_token
        self.base_url = "https://serv.amazingmarvin.com/api"  # Removed v1 from URL
        self.headers = {"X-API-Token": api_key}

    def _make_request(
        self, method: str, endpoint: str, data: dict | None = None
    ) -> Any:
        """Make a request to the API"""
        url = f"{self.base_url}{endpoint}"
        logger.debug("Making %s request to %s", method, url)

        try:
            if method.lower() == "get":
                response = requests.get(url, headers=self.headers)
            elif method.lower() == "post":
                response = requests.post(url, headers=self.headers, json=data)
            elif method.lower() == "put":
                response = requests.put(url, headers=self.headers, json=data)
            elif method.lower() == "delete":
                response = requests.delete(url, headers=self.headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()

            # Handle 204 No Content responses
            no_content_status = 204
            if response.status_code == no_content_status or not response.content:
                return {}

            return response.json()
        except requests.exceptions.HTTPError:
            logger.exception("HTTP error")
            raise
        except requests.exceptions.RequestException:
            logger.exception("Request error")
            raise

    def _full_access_headers(self) -> dict[str, str]:
        """Return the headers for the full access API.

        Raises:
            MarvinFullAccessError: When no full access token is set
        """
        if not self.full_access_token:
            raise MarvinFullAccessError(
                "This operation needs the full access token. "
                "Set AMAZING_MARVIN_FULL_ACCESS_TOKEN in your environment, "
                "then try again."
            )
        return {"X-Full-Access-Token": self.full_access_token}

    def _make_full_access_request(
        self,
        method: str,
        endpoint: str,
        data: dict | None = None,
        params: dict | None = None,
    ) -> Any:
        """Make a request to the full access API."""
        url = f"{self.base_url}{endpoint}"
        headers = self._full_access_headers()
        logger.debug("Making %s request to %s", method, url)

        try:
            if method.lower() == "get":
                response = requests.get(url, headers=headers, params=params)
            elif method.lower() == "post":
                response = requests.post(url, headers=headers, json=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            response.raise_for_status()

            # Handle 204 No Content responses
            no_content_status = 204
            if response.status_code == no_content_status or not response.content:
                return {}

            return response.json()
        except requests.exceptions.HTTPError:
            logger.exception("HTTP error")
            raise
        except requests.exceptions.RequestException:
            logger.exception("Request error")
            raise

    def get_tasks(self, date: str | None = None) -> list[dict]:
        """Get all tasks and projects (use /todayItems or /dueItems for scheduled/due, or /children for subtasks)"""
        # The Marvin API does not provide a /tasks endpoint. Use /todayItems for scheduled items, /dueItems for due, or /children for subtasks.
        endpoint = "/todayItems"
        if date:
            endpoint += f"?date={date}"
        return self._make_request("get", endpoint)

    def get_task(self, task_id: str) -> dict:
        """Get a task, a project, or a category by ID. This needs the full access token."""
        return self.get_doc(task_id)

    def get_projects(self) -> list[dict]:
        """
        Get all projects (as categories with type 'project').

        Note: "Work" and "Personal" are default projects created for most users.
        """
        categories = self.get_categories()
        return [cat for cat in categories if cat.get("type") == "project"]

    def get_categories(self) -> list[dict]:
        """Get all categories"""
        return self._make_request("get", "/categories")

    def get_labels(self) -> list[dict]:
        """Get all labels"""
        return self._make_request("get", "/labels")

    def get_due_items(self) -> list[dict]:
        """Get all due items (experimental endpoint)"""
        return self._make_request("get", "/dueItems")

    def get_done_items(self, date: str | None = None) -> list[dict]:
        """Get completed/done items, optionally filtered by completion date

        Args:
            date: Optional date in YYYY-MM-DD format to filter by completion date.
                 If not provided, defaults to today's completed items.

        Returns:
            List of completed items, filtered by completion date if specified
        """
        endpoint = "/doneItems"
        if date:
            endpoint += f"?date={date}"
        return self._make_request("get", endpoint)

    def get_all_tasks_for_date(self, date: str) -> list[dict]:
        """Get all tasks for a specific date, including completed ones.

        Args:
            date: Date in YYYY-MM-DD format

        Returns:
            List of tasks for that date (both completed and pending)
        """
        try:
            # Try different approaches to get completed tasks
            result = []

            # 1. Try todayItems with date parameter
            today_items = self._make_request("get", f"/todayItems?date={date}")
            result.extend(today_items)

            # 2. Try any additional endpoints that might have completed tasks
            # The API might have other ways to access completed items
        except Exception as e:
            logger.warning("Could not get tasks for date %s: %s", date, e)
            return []
        else:
            return result

    def get_children(self, parent_id: str) -> list[dict]:
        """Get child tasks of a specific parent task or project (experimental endpoint)"""
        try:
            return self._make_request("get", f"/children?parentId={parent_id}")
        except requests.exceptions.HTTPError as e:
            not_found_status = 404
            if e.response.status_code == not_found_status:
                logger.warning(
                    "Children endpoint not available for parent %s", parent_id
                )
                return []
            raise

    def create_task(self, task_data: dict) -> dict:
        """Create a new task (uses /addTask endpoint)"""
        return self._make_request("post", "/addTask", data=task_data)

    def mark_task_done(self, item_id: str, timezone_offset: int = 0) -> dict:
        """Mark a task as done (experimental endpoint)"""
        return self._make_request(
            "post",
            "/markDone",
            data={"itemId": item_id, "timeZoneOffset": timezone_offset},
        )

    def test_api_connection(self) -> str:
        """Test API connection and credentials"""
        url = f"{self.base_url}/test"
        try:
            response = requests.post(url, headers=self.headers)
            response.raise_for_status()
            return response.text.strip()  # Returns "OK" as plain text
        except requests.exceptions.RequestException:
            logger.exception("API connection test failed")
            raise

    def start_time_tracking(self, task_id: str) -> dict:
        """Start time tracking for a task (experimental endpoint)"""
        return self._make_request(
            "post", "/track", data={"taskId": task_id, "action": "START"}
        )

    def stop_time_tracking(self, task_id: str) -> dict:
        """Stop time tracking for a task (experimental endpoint)"""
        return self._make_request(
            "post", "/track", data={"taskId": task_id, "action": "STOP"}
        )

    def get_time_tracks(self, task_ids: list[str]) -> dict:
        """Get time tracking data for specific tasks (experimental endpoint)"""
        return self._make_request("post", "/tracks", data={"taskIds": task_ids})

    def claim_reward_points(self, points: int, item_id: str, date: str) -> dict:
        """Claim reward points for completing a task"""
        return self._make_request(
            "post",
            "/claimRewardPoints",
            data={"points": points, "itemId": item_id, "date": date},
        )

    def get_kudos_info(self) -> dict:
        """Get kudos information"""
        return self._make_request("get", "/kudos")

    def get_goals(self) -> list[dict]:
        """Get all goals"""
        return self._make_request("get", "/goals")

    def get_account_info(self) -> dict:
        """Get account information"""
        return self._make_request("get", "/me")

    def get_currently_tracked_item(self) -> dict:
        """Get currently tracked item"""
        result = self._make_request("get", "/trackedItem")
        if not result:
            return {"message": "No item currently being tracked"}
        return result

    def create_project(self, project_data: dict) -> dict:
        """Create a new project (experimental endpoint)"""
        return self._make_request("post", "/addProject", data=project_data)

    def update_task(self, task_id: str, task_data: dict) -> dict:
        """Update a task. This needs the full access token.

        Marvin writes each field exactly as given. It does not check dates,
        numbers, or types. Wrong data can make Marvin fail.

        Args:
            task_id: ID of the task to update
            task_data: The fields to set. Each key is a Marvin field name

        Returns:
            The updated task document
        """
        return self.update_doc(task_id, build_setters(task_data))

    def delete_task(self, task_id: str) -> dict:
        """Delete a task. This needs the full access token.

        Marvin has no Trash for API deletes. Read the task with get_task
        first when you want a copy of the data.

        Args:
            task_id: ID of the task to delete

        Returns:
            The delete response. The response body can be empty
        """
        return self.delete_doc(task_id)

    def get_doc(self, doc_id: str) -> dict:
        """Get a document by ID. This needs the full access token.

        The document can be a task, a project, or a category. Marvin
        returns 200 also when the document does not exist. The body then
        holds an "error" field.

        Raises:
            MarvinFullAccessError: When no full access token is set
            MarvinNotFoundError: When Marvin has no document with this ID

        Returns:
            The document
        """
        result = self._make_full_access_request("get", "/doc", params={"id": doc_id})
        if isinstance(result, dict) and result.get("error"):
            raise MarvinNotFoundError(
                f"Marvin has no item with ID '{doc_id}' "
                f"(error: {result.get('error')}, reason: {result.get('reason')})."
            )
        return result

    def update_doc(self, doc_id: str, setters: list[dict[str, Any]]) -> dict:
        """Update a document. This needs the full access token.

        Args:
            doc_id: ID of the document to update
            setters: The setters for the /doc/update endpoint. Use
                build_setters to make the setters from a fields dict

        Returns:
            The updated document
        """
        return self._make_full_access_request(
            "post", "/doc/update", data={"itemId": doc_id, "setters": setters}
        )

    def delete_doc(self, doc_id: str) -> dict:
        """Delete a document. This needs the full access token.

        Marvin has no Trash for API deletes.

        Args:
            doc_id: ID of the document to delete

        Returns:
            The delete response. The response body can be empty
        """
        return self._make_full_access_request(
            "post", "/doc/delete", data={"itemId": doc_id}
        )
