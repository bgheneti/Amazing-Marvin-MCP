# 🚀 Amazing Marvin AI Assistant Integration

[![PyPI version](https://img.shields.io/pypi/v/amazing-marvin-mcp.svg)](https://pypi.org/project/amazing-marvin-mcp/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Model Context Protocol](https://img.shields.io/badge/MCP-Compatible-brightgreen.svg)](https://modelcontextprotocol.io/)
[![LightNow capabilities](https://lightnow.ai/badge/io.github.bgheneti/amazing-marvin-mcp)](https://lightnow.ai/servers/io.github.bgheneti/amazing-marvin-mcp)

> Connect your Amazing Marvin productivity system with AI assistants for smarter task management

<a href="https://youtu.be/xdB8DevqTik">
<img src="https://github.com/user-attachments/assets/d073cba7-3bdd-42de-ad11-37de7a2e752a" width="600"/>
</a>

## 📋 Table of Contents

- [What is this?](#-what-is-this)
- [Quick Start (2 minutes)](#-quick-start-2-minutes)
- [What can you do with this?](#-what-can-you-do-with-this)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage Examples](#-usage-examples)
- [Troubleshooting](#-troubleshooting)
- [FAQ](#-faq)
- [Development](#-development)
- [Privacy & Security](#-privacy--security)

## 🎯 What is this?


This connects your [Amazing Marvin](https://amazingmarvin.com/) productivity system with AI assistants like Claude, Cursor, and others. Instead of manually copying your tasks and projects into chat, your AI assistant can see and help with your actual Amazing Marvin data.

### ✨ Key Benefits

- 🔄 **Stay in sync** - Your AI assistant always sees your current tasks, projects, and goals
- 📋 **Smart help** - Get personalized advice based on your actual workload and priorities
- ⚡ **Save time** - No more copy-pasting task lists or explaining your projects
- 🎯 **Better focus** - AI helps you identify what's most important right now
- 🔒 **Private** - Your data stays between Amazing Marvin and your AI assistant

## ⚡ Quick Start (2 minutes)

### Step 1: Get your Amazing Marvin API key
1. Open Amazing Marvin → Settings → API (navigating [here](https://app.amazingmarvin.com/pre?api) may be easier on mobile)
2. Enable the API and copy your token
3. Keep this handy! 🔑

### Step 2: Install
**Easy way (Smithery):**
```bash
npx -y @smithery/cli mcp add @bgheneti/amazing-marvin-mcp --client claude
```
Paste the API key when prompted

**Alternative (pip):**
```bash
pip install amazing-marvin-mcp
```
Then add to your AI client config (see [installation guide](#-installation))

### Step 3: Verify it's working
Ask your AI: *"What tasks do I have today?"*

🎉 **That's it!** Your AI can now see your Amazing Marvin data.

---

## 💡 What can you do with this?

Once connected, your AI assistant becomes your personal productivity coach with access to your real Amazing Marvin data:

### 📅 Daily Planning Help
*"What should I focus on today?"* - Get personalized recommendations based on your actual deadlines and priorities

*"I'm feeling overwhelmed - what's most important?"* - AI helps you cut through the noise and identify what really matters

### 🎯 Project Insights
*"How is my website redesign project going?"* - See progress, completed tasks, and what's left to do

*"Show me everything related to client work this week"* - Get organized views of your tasks by project or category

### 📊 Progress Tracking
*"What did I accomplish this week?"* - Review your productivity patterns and celebrate wins

*"Which days am I most productive?"* - Understand your patterns to plan better

### ⏰ Smart Scheduling
*"What's overdue and needs attention?"* - Never lose track of important deadlines

*"Help me plan tomorrow based on what I have scheduled"* - Get realistic daily plans that work

### ⏱️ Time Tracking
*"Start tracking time on this task"* - Seamlessly manage time tracking from your AI chat

*"What have I been working on today?"* - Review your time allocation and focus

**Why this is better than generic productivity advice:** Your AI sees your actual tasks, deadlines, and progress - so the help you get is personalized to your real situation, not generic tips.

**Note:** This covers most Amazing Marvin features, though some advanced customizations and strategies have limited API access.

## 📦 Installation

### Option 1: Docker (Easiest for Production)

Run the pre-built Docker container from GitHub Container Registry:

```bash
docker pull ghcr.io/bgheneti/amazing-marvin-mcp:latest
```

**Usage:**
```bash
docker run -e AMAZING_MARVIN_API_KEY="your-api-key-here" \
  ghcr.io/bgheneti/amazing-marvin-mcp:latest
```

**Why choose Docker:**
- ✅ No Python installation required
- ✅ Consistent environment across systems
- ✅ Multi-platform support (Intel/AMD and ARM processors including Apple Silicon)
- ✅ Easy updates with `docker pull`

**Available tags:**
- `latest` - Most recent stable release
- `1.0.1`, `1.0`, `1` - Specific version tags
- `main` - Latest development build

### Option 2: Smithery
```bash
npx -y @smithery/cli install @bgheneti/amazing-marvin-mcp --client claude
```
[Visit Smithery Registry](https://smithery.ai/server/@bgheneti/amazing-marvin-mcp) for other clients.

### Option 3: Pip + Manual Config

**Why choose this option:**
- ✅ Works with any MCP-compatible AI client
- ✅ Easy to update: just `pip install --upgrade amazing-marvin-mcp`

#### Prerequisites
- ✅ Python 3.10+
- ✅ Claude Desktop, Cursor, Windsurf, VS Code, or another MCP client
- ✅ Amazing Marvin account with API access

#### Installation
```bash
# Install from PyPI (recommended)
pip install amazing-marvin-mcp
```

#### 📱 Client Configuration

<details>
<summary>🖥️ Claude Desktop</summary>

Add to your `claude_desktop_config.json`:

**📍 Config file locations:**
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "amazing-marvin": {
      "command": "python",
      "args": ["-m", "amazing_marvin_mcp"],
      "env": {
        "AMAZING_MARVIN_API_KEY": "your-api-key-here"
      }
    }
  }
}
```
</details>

<details>
<summary>🎯 Cursor</summary>

Add to your MCP settings:

```json
{
  "mcpServers": {
    "amazing-marvin": {
      "command": "python",
      "args": ["-m", "amazing_marvin_mcp"],
      "env": {
        "AMAZING_MARVIN_API_KEY": "your-api-key-here"
      }
    }
  }
}
```
</details>

<details>
<summary>💨 Windsurf</summary>

Add to your Windsurf MCP configuration:

```json
{
  "mcpServers": {
    "amazing-marvin": {
      "command": "python",
      "args": ["-m", "amazing_marvin_mcp"],
      "env": {
        "AMAZING_MARVIN_API_KEY": "your-api-key-here"
      }
    }
  }
}
```
</details>

<details>
<summary>🆚 VS Code</summary>

Add to your VS Code MCP configuration:

```json
{
  "mcpServers": {
    "amazing-marvin": {
      "command": "python",
      "args": ["-m", "amazing_marvin_mcp"],
      "env": {
        "AMAZING_MARVIN_API_KEY": "your-api-key-here"
      }
    }
  }
}
```
</details>

## ⚙️ Configuration

The MCP needs one setting, and accepts one optional setting.

**Required:**

| Setting | How to get it |
|---|---|
| `AMAZING_MARVIN_API_KEY` | Open Amazing Marvin → Settings → API. Enable the API and copy the API token. |

**Optional — edit and delete tools:**

| Setting | How to get it |
|---|---|
| `AMAZING_MARVIN_FULL_ACCESS_TOKEN` | On the same API settings page, copy the full access token. |

Set `AMAZING_MARVIN_FULL_ACCESS_TOKEN` only when you want the edit and delete tools. These tools are:

- `get_item_by_id()` — Read a task, a project, or a category by exact ID
- `update_task()`, `update_project()`, `update_category()` — Change item data
- `delete_task()`, `delete_project()`, `delete_category()` — Remove items

Safety notes for these tools:

- The delete tools need `confirm=true`. They do nothing while `confirm` is false.
- `delete_project()` and `delete_category()` refuse while the item has open child items. The refusal lists the child items. Complete, move, or delete the child items first.
- `update_task()` cannot complete a task. Use `mark_task_done()`.
- Marvin has no Trash for API deletes. Each delete response holds a copy of the item data, so you keep the data for a manual undo.
- Marvin writes exactly what the tools send. The tools check the common fields before they send data.

Example config with both settings:

```json
{
  "mcpServers": {
    "amazing-marvin": {
      "command": "python",
      "args": ["-m", "amazing_marvin_mcp"],
      "env": {
        "AMAZING_MARVIN_API_KEY": "your-api-key-here",
        "AMAZING_MARVIN_FULL_ACCESS_TOKEN": "your-full-access-token-here"
      }
    }
  }
}
```

## 💡 Usage Examples

The MCP provides specific tools that your AI can use. Simply ask your AI to help with productivity tasks and it will use the appropriate tools:

| What you might ask | Tools the AI will use |
|-------------------|----------------------|
| *"What should I focus on today?"* | `get_daily_productivity_overview()` |
| *"What tasks do I have today?"* | `get_daily_productivity_overview()` or `get_tasks()` |
| *"Show me my projects"* | `get_projects()` |
| *"What's overdue?"* | `get_due_items()` or `get_daily_productivity_overview()` |
| *"Create a new task for X"* | `create_task()` |
| *"Mark task Y as done"* | `mark_task_done()` |
| *"Start tracking time on this"* | `start_time_tracking()` |
| *"Change the due date of my task to Friday"* | `update_task()` |
| *"Move this task to my Website project"* | `update_task()` |
| *"Delete the task I made by mistake"* | `delete_task()` with `confirm=true` |
| *"Rename my project and set high priority"* | `update_project()` |

### 📁 How it understands your setup

Your AI assistant automatically understands your Amazing Marvin structure:

- **Work & Personal projects** - Keeps your professional and personal tasks organized
- **Categories and labels** - Knows how you've organized your productivity system
- **Due dates and priorities** - Understands what's urgent vs. important
- **Completed vs. pending** - Tracks your progress and momentum

No need to explain your system - your AI just gets it!

## 🔧 Troubleshooting

### ❌ Common Issues

<details>
<summary><strong>"API key not found" error</strong></summary>

**Problem**: The MCP can't find your API key.

**Solutions**:
1. Verify your API key is correct in Amazing Marvin Settings → API
2. Check the environment variable: `echo $AMAZING_MARVIN_API_KEY`
3. Restart your AI client after setting the key
4. Ensure no extra spaces in your API key
</details>

<details>
<summary><strong>"Connection refused" or timeout errors</strong></summary>

**Problem**: Can't connect to Amazing Marvin API.

**Solutions**:
1. Check your internet connection
2. Verify Amazing Marvin service status
3. Try the connection test: `python -c "import requests; print(requests.get('https://serv.amazingmarvin.com/api').status_code)"`
4. Check if you're behind a corporate firewall
</details>

<details>
<summary><strong>AI says "I don't see any Amazing Marvin data"</strong></summary>

**Problem**: MCP is running but not returning data.

**Solutions**:
1. Ask explicitly: *"Use the Amazing Marvin tool to get my tasks"*
2. Check if you have any tasks in Amazing Marvin
3. Verify API permissions in Amazing Marvin settings
4. Restart your AI client
</details>

<details>
<summary><strong>Python module not found</strong></summary>

**Problem**: `ModuleNotFoundError: No module named 'amazing_marvin_mcp'`

**Solutions**:
1. Reinstall: `pip install --force-reinstall amazing-marvin-mcp`
2. Check Python path: `python -c "import sys; print(sys.path)"`
3. Use full path: `which python` and use that in your config
</details>

## ❓ Common Questions

<details>
<summary><strong>Is my data safe?</strong></summary>

Absolutely! Your Amazing Marvin data stays between you, Amazing Marvin, and your AI assistant. The connection runs on your computer - nothing is stored on external servers or shared with anyone else.
</details>

<details>
<summary><strong>Which AI assistants work with this?</strong></summary>

Any AI assistant that supports the Model Context Protocol, including Claude Desktop, Cursor, VS Code, and Windsurf. More are being added regularly.
</details>

<details>
<summary><strong>What can my AI assistant see?</strong></summary>

Your AI can see:
- ✅ Your tasks, projects, and categories
- ✅ Due dates, priorities, and completion status
- ✅ Time tracking and goals
- ✅ Labels and organizational structure
- ✅ Productivity history and patterns

Basically everything you see in Amazing Marvin, your AI can see too.
</details>

<details>
<summary><strong>Will this make my AI assistant slower?</strong></summary>

Not noticeably. The system fetches your data from Amazing Marvin when you ask productivity questions. Response time depends on your internet connection, but it's usually very quick.
</details>

<details>
<summary><strong>Can my AI assistant change my tasks?</strong></summary>

Yes, if you ask it to! Your AI can:
- ✅ Create new tasks and projects
- ✅ Mark tasks as done
- ✅ Start and stop time tracking
- ✅ Organize tasks in batches
- ✅ Edit tasks, projects, and categories (needs the full access token)
- ✅ Delete tasks, projects, and categories (needs the full access token and `confirm=true`)

Don't worry - it only makes changes when you specifically ask it to. The delete tools need `confirm=true`, and each delete response holds a copy of the deleted item data.
</details>

<details>
<summary><strong>Can I see completed tasks?</strong></summary>

Yes! The MCP can find and display completed tasks in several ways:

**📊 In Daily Focus View:**
- ✅ Shows today's completed tasks alongside pending ones
- ✅ Includes completion count and productivity notes
- ✅ Separates completed from pending for clear progress tracking

**📁 In Project Overviews:**
- ✅ Lists completed vs pending tasks separately
- ✅ Shows completion rate and progress summary
- ✅ Provides detailed task breakdowns

**🔍 Efficient Historical Access:**
- ✅ Get completed tasks for any specific date (e.g., "June 10th")
- ✅ Flexible time range summaries (1 day, 7 days, 30 days, or custom date ranges)
- ✅ **Complete task data included** - no additional API calls needed for task details
- ✅ **Smart caching** - historical data cached for 10 minutes to avoid redundant calls
- ✅ Project-wise completion analytics with resolved project names
- ✅ Efficient API filtering with cache hit rate tracking
- ✅ Real-time access to completion timestamps and project correlations
</details>

<details>
<summary><strong>What can't the MCP do?</strong></summary>

**✅ Now included (needs the full access token, see Configuration):**
- ✅ Edit tasks, projects, and categories
- ✅ Delete tasks, projects, and categories (needs `confirm=true`)

**🚫 Cannot Delete or Remove:**
- ❌ Remove labels or goals
- ❌ Clear time tracking history

**📝 Cannot Edit:**
- ❌ Advanced Amazing Marvin features (strategies, rewards setup)

**📚 Limited Access:**
- ❌ Full historical completed task archive
- ❌ Detailed time tracking reports (only basic tracking)
- ❌ Private notes or sensitive data

For these operations, use the Amazing Marvin app directly.
</details>

<details>
<summary><strong>How often is the data updated?</strong></summary>

Data is fetched in real-time with each request to Amazing Marvin's API. There's no background syncing or caching - you always get the most current data from your Amazing Marvin account.
</details>

## 👨‍💻 Development

### 🛠️ Setup
```bash
git clone https://github.com/bgheneti/Amazing-Marvin-MCP.git
cd Amazing-Marvin-MCP
pip install -e ".[dev]"
pre-commit install
```

### 🔑 Set your API key

**Option A: Environment variable**
```bash
export AMAZING_MARVIN_API_KEY="your-api-key-here"
```

**Option B: Create a `.env` file**
```env
AMAZING_MARVIN_API_KEY=your-api-key-here

# Optional: only for the edit and delete tools
AMAZING_MARVIN_FULL_ACCESS_TOKEN=your-full-access-token-here
```

### 🧪 Testing
```bash
pytest tests/ -v
```

**⚠️ Note**: Tests create temporary items in your Amazing Marvin account with `[TEST]` prefixes. These may need manual cleanup due to API limitations.

The write-operation tests also need both tokens. These tests skip when a token is missing.

### 📋 Code Quality
```bash
# Run all checks
pre-commit run --all-files

# Individual tools
ruff check .          # Linting
ruff format .         # Formatting
mypy .               # Type checking
pytest tests/        # Tests
```

### 🔄 Available Tools
The MCP provides 35 comprehensive tools to AI assistants:

**📖 Read Operations:**
- `get_daily_productivity_overview()` - **PRIMARY** comprehensive daily view (today's tasks, overdue, completed, planning insights)
- `get_tasks()` - Today's scheduled items only
- `get_projects()` - All projects
- `get_categories()` - All categories
- `get_due_items()` - Overdue/due items only
- `get_child_tasks(
    parent_id: str,
    recursive: bool = False
  )` - Subtasks of a parent task/project
- `get_all_tasks(
    label: str = None
  )` - Find all tasks with optional label filter (comprehensive search)
- `get_labels()` - Task labels
- `get_goals()` - Goals and objectives
- `get_account_info()` - Account details
- `get_completed_tasks()` - Completed items with date categorization (defaults to past 7 days)
- `get_completed_tasks_for_date(
    date: str
  )` - Completed items for specific date (YYYY-MM-DD format)
- `get_productivity_summary_for_time_range(
    days: int = 7,
    start_date: str = None,
    end_date: str = None
  )` - Flexible productivity analytics
- `get_currently_tracked_item()` - Active time tracking

**✏️ Write Operations:**
- `create_task(
    title: str,
    project_id: str = None,
    category_id: str = None,
    due_date: str = None,
    note: str = None
  )` - Create new tasks
- `mark_task_done(
    item_id: str,
    timezone_offset: int = 0
  )` - Complete tasks
- `create_project(
    title: str,
    project_type: str = "project"
  )` - Create new projects
- `start_time_tracking(
    task_id: str
  )` - Begin time tracking
- `stop_time_tracking(
    task_id: str
  )` - End time tracking
- `batch_mark_done(
    task_ids: list[str]
  )` - Complete multiple tasks
- `batch_create_tasks(
    task_list: list[str],
    project_id: str = None,
    category_id: str = None
  )` - Create multiple tasks
- `claim_reward_points(
    points: int,
    item_id: str,
    date: str
  )` - Claim kudos points
- `get_kudos_info()` - Get reward system and kudos information

**✏️ Edit & Delete Operations (need the full access token):**
- `get_item_by_id(
    item_id: str
  )` - Read a task, a project, or a category by exact ID
- `update_task(
    task_id: str,
    title: str = None,
    note: str = None,
    due_date: str = None,
    scheduled_date: str = None,
    parent_id: str = None,
    priority: str = None,
    done: bool = None,
    label_ids: list[str] = None,
    additional_fields: dict = None
  )` - Change task data. Give only the fields that change
- `update_project(
    project_id: str,
    title: str = None,
    note: str = None,
    priority: str = None,
    due_date: str = None,
    scheduled_date: str = None,
    parent_id: str = None,
    done: bool = None,
    additional_fields: dict = None
  )` - Change project data
- `update_category(
    category_id: str,
    title: str = None,
    note: str = None,
    color: str = None,
    icon: str = None,
    parent_id: str = None,
    additional_fields: dict = None
  )` - Change category data
- `delete_task(
    task_id: str,
    confirm: bool = False
  )` - Delete a task. Needs `confirm=true`. The response holds a copy of the task data
- `delete_project(
    project_id: str,
    confirm: bool = False
  )` - Delete a project. Needs `confirm=true`. The tool refuses while the project has open child items
- `delete_category(
    category_id: str,
    confirm: bool = False
  )` - Delete a category. Needs `confirm=true`. The tool refuses while the category has open child items

**🔧 Utility Operations:**
- `test_api_connection()` - Verify API connectivity
- `get_project_overview(
    project_id: str
  )` - Project analytics
- `get_daily_focus()` - Daily priorities
- `get_productivity_summary()` - Performance metrics
- `time_tracking_summary()` - Time analytics
- `quick_daily_planning()` - Planning assistance
- `create_project_with_tasks(
    project_title: str,
    task_titles: list[str],
    project_type: str = "project"
  )` - Project setup
- `get_time_tracks(
    task_ids: list[str]
  )` - Time tracking history

## 🤝 Contributing

### 🚀 Publishing New Versions

This project uses automated publishing to PyPI via GitHub Actions.

**For maintainers:**
```bash
# Make your changes and test them
pytest tests/ -v
ruff check src/
mypy src/amazing_marvin_mcp/

# Use the release script to bump version and create tag
python scripts/release.py patch   # for bug fixes
python scripts/release.py minor   # for new features
python scripts/release.py major   # for breaking changes

# Push to trigger CI and PyPI publish
git push origin main
git push origin v1.x.x
```

**The workflow:**
1. ✅ Tests run on Python 3.8-3.12
2. ✅ Linting and type checking pass
3. 📦 Package is built and checked
4. 🚀 Published to PyPI automatically on version tags

### 🔧 Local Development Setup
```bash
git clone https://github.com/bgheneti/Amazing-Marvin-MCP.git
cd Amazing-Marvin-MCP
pip install -e ".[dev]"
pre-commit install
```

### 🧪 Testing
You can also manually publish to Test PyPI by running the workflow manually on GitHub.

## 🔒 Privacy & Security

### 🛡️ Your Data Protection
- **Local Processing**: MCP runs entirely on your machine
- **Direct Connection**: Data goes directly from Amazing Marvin to your AI
- **No Cloud Storage**: Nothing is stored on external servers
- **API Key Security**: Store your key securely using environment variables

### 🔐 Best Practices
- ✅ Use environment variables for API keys (not config files)
- ✅ Don't share your API key in screenshots or logs
- ✅ Keep your API key secure and treat it like a password

### ⚖️ Performance & Limitations

**What to expect:**
- Your AI assistant fetches fresh data from Amazing Marvin when you ask questions
- Historical data is cached briefly to avoid repeated requests
- Response time depends on your internet connection to Amazing Marvin
- Very frequent requests might occasionally hit rate limits (just wait a moment)

**Technical details:**
- Data is fetched in real-time for accuracy
- Some data is cached for 10 minutes to improve speed
- Batch operations work efficiently for multiple tasks
- All the core Amazing Marvin features are supported

## 📄 License

MIT License - see [LICENSE](https://opensource.org/licenses/MIT) for details.

---

<div align="center">

**Made with ❤️ for Amazing Marvin users**

[Report Issues](https://github.com/bgheneti/Amazing-Marvin-MCP/issues) • [Suggest Improvements](https://github.com/bgheneti/Amazing-Marvin-MCP/issues/new) • [Star on GitHub](https://github.com/bgheneti/Amazing-Marvin-MCP)

</div>
