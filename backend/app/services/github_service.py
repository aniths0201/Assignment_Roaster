import logging
import httpx
from app.config import settings

logger = logging.getLogger(__name__)

GITHUB_API_BASE = "https://api.github.com"
MAX_FILES_TO_FETCH = 10
MAX_FILE_SIZE_BYTES = 50_000

IMPORTANT_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".java", ".cpp", ".c", ".rs"}
SKIP_DIRS = {"node_modules", ".git", "__pycache__", "dist", "build", ".venv", "venv"}


def _get_headers() -> dict:
    headers = {"Accept": "application/vnd.github.v3+json"}
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"token {settings.GITHUB_TOKEN}"
    return headers


async def fetch_repo_contents(github_url: str) -> dict:
    parts = github_url.rstrip("/").split("/")
    owner, repo = parts[-2], parts[-1]
    headers = _get_headers()

    async with httpx.AsyncClient(timeout=30.0) as client:
        repo_resp = await client.get(f"{GITHUB_API_BASE}/repos/{owner}/{repo}", headers=headers)
        repo_resp.raise_for_status()
        repo_info = repo_resp.json()

        tree_resp = await client.get(
            f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees/HEAD?recursive=1",
            headers=headers,
        )
        tree_resp.raise_for_status()
        tree_data = tree_resp.json()

        files = []
        fetched = 0
        tree_items = tree_data.get("tree", [])

        readme_items = [item for item in tree_items if item.get("path", "").lower() == "readme.md"]
        source_items = [
            item for item in tree_items
            if item.get("type") == "blob"
            and any(item["path"].endswith(ext) for ext in IMPORTANT_EXTENSIONS)
            and not any(skip in item["path"] for skip in SKIP_DIRS)
            and item.get("size", 0) < MAX_FILE_SIZE_BYTES
        ]

        priority_items = readme_items + source_items

        for item in priority_items:
            if fetched >= MAX_FILES_TO_FETCH:
                break
            path = item.get("path", "")
            try:
                content_resp = await client.get(
                    f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}",
                    headers=headers,
                )
                if content_resp.status_code == 200:
                    content_data = content_resp.json()
                    import base64
                    content = base64.b64decode(content_data.get("content", "")).decode("utf-8", errors="replace")
                    files.append({"path": path, "content": content[:5000]})
                    fetched += 1
            except Exception as e:
                logger.warning("Failed to fetch %s: %s", path, e)

        file_tree = [item["path"] for item in tree_items if item.get("type") == "blob"]

    return {
        "owner": owner,
        "repo": repo,
        "full_name": repo_info.get("full_name"),
        "description": repo_info.get("description", ""),
        "language": repo_info.get("language", ""),
        "stars": repo_info.get("stargazers_count", 0),
        "file_tree": file_tree[:100],
        "files": files,
    }
