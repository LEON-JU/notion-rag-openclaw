"""
Notion Client Module
Directly uses Notion API (not through MCP)
"""
import requests
import time
from typing import List, Dict, Any, Optional
from src.config import Config


class NotionClient:
    """Notion API Client"""

    def __init__(self, integration_token: Optional[str] = None, api_url: Optional[str] = None):
        """
        Initialize Notion client

        Args:
            integration_token: Integration Token (defaults to reading from configuration)
            api_url: API URL (defaults to reading from configuration)
        """
        self.api_key = integration_token or Config.NOTION_INTEGRATION_TOKEN
        self.api_url = api_url or Config.NOTION_API_URL

        if not self.api_key:
            raise ValueError("Notion Integration Token is not set. Please set the NOTION_INTEGRATION_TOKEN environment variable.")

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }

    def _request(self, method: str, endpoint: str, data: dict = None) -> Dict[str, Any]:
        """
        Send an HTTP request

        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request data

        Returns:
            Response JSON
        """
        url = f"{self.api_url}/{endpoint}"
        response = requests.request(method, url, headers=self.headers, json=data)

        if response.status_code == 429:
            # Rate limit, wait and retry
            retry_after = int(response.headers.get("Retry-After", 1))
            print(f"⏳ Rate limit exceeded, waiting {retry_after} seconds...")
            time.sleep(retry_after)
            return self._request(method, endpoint, data)

        response.raise_for_status()
        return response.json()

    def search_pages(self, query: str = "") -> List[Dict[str, Any]]:
        """
        Search pages

        Args:
            query: Search query (empty string returns all)

        Returns:
            List of pages
        """
        data = {}
        if query:
            data["query"] = query

        response = self._request("POST", "search", data)
        results = response.get("results", [])
        pages = [r for r in results if r.get("object") == "page"]

        print(f"🔍 Found {len(pages)} pages")
        return pages

    def get_page(self, page_id: str) -> Dict[str, Any]:
        """
        Get page information

        Args:
            page_id: Page ID

        Returns:
            Page information
        """
        return self._request("GET", f"pages/{page_id}")

    def get_page_title(self, page: Dict[str, Any]) -> str:
        """
        Get page title

        Args:
            page: Page object

        Returns:
            Title
        """
        title = ""
        title_prop = page.get("properties", {}).get("title", {})

        if title_prop.get("type") == "title":
            title_parts = title_prop.get("title", [])
            if title_parts:
                title = title_parts[0].get("plain_text", "Untitled")

        return title or "Untitled"

    def get_page_content(self, page_id: str) -> str:
        """
        Get page content (recursively extract all blocks)

        Args:
            page_id: Page ID

        Returns:
            Page text content
        """
        blocks = self.get_blocks(page_id)
        content = self._extract_text_from_blocks(blocks)
        return content

    def get_blocks(self, block_id: str, start_cursor: str = None) -> List[Dict[str, Any]]:
        """
        Get child blocks of a block

        Args:
            block_id: Block ID
            start_cursor: Pagination cursor

        Returns:
            List of blocks
        """
        url = f"blocks/{block_id}/children"
        if start_cursor:
            url += f"?start_cursor={start_cursor}"

        response = self._request("GET", url)
        blocks = response.get("results", [])

        # Recursively get child blocks
        for block in blocks:
            if block.get("has_children"):
                child_blocks = self.get_blocks(block["id"])
                block["children"] = child_blocks

        return blocks

    def _extract_text_from_blocks(self, blocks: List[Dict[str, Any]]) -> str:
        """
        Extract text from blocks

        Args:
            blocks: List of blocks

        Returns:
            Extracted text
        """
        text_parts = []

        for block in blocks:
            block_type = block.get("type")

            # Extract text content
            if block_type in ["paragraph", "heading_1", "heading_2", "heading_3", "bulleted_list_item", "numbered_list_item", "quote", "to_do"]:
                content = block.get(block_type, {})
                rich_text = content.get("rich_text", [])

                for rt in rich_text:
                    if rt.get("type") == "text":
                        text_parts.append(rt["text"]["content"])

                # Process child blocks
                if block.get("has_children"):
                    child_text = self._extract_text_from_blocks(block.get("children", []))
                    if child_text:
                        text_parts.append(child_text)

            elif block_type == "code":
                code_content = block.get("code", {})
                rich_text = code_content.get("rich_text", [])
                for rt in rich_text:
                    if rt.get("type") == "text":
                        text_parts.append(rt["text"]["content"])

            elif block_type == "divider":
                text_parts.append("\n---\n")

        return "\n".join(text_parts)

    def get_page_url(self, page_id: str) -> str:
        """
        Get page URL

        Args:
            page_id: Page ID

        Returns:
            Page URL
        """
        return f"https://notion.so/{page_id.replace('-', '')}"


if __name__ == "__main__":
    # Test Notion client
    print("🧪 Testing Notion Client...")

    try:
        client = NotionClient()

        # Search pages
        print("\n📄 Searching pages...")
        pages = client.search_pages()

        if pages:
            print(f"✅ Found {len(pages)} pages\n")

            # Get content of the first page
            page = pages[0]
            page_id = page["id"]
            title = client.get_page_title(page)

            print(f"📖 Page title: {title}")
            print(f"🔗 Page link: {client.get_page_url(page_id)}")

            content = client.get_page_content(page_id)
            print(f"\n📝 Page content ({len(content)} characters):")
            print(content[:500] + "..." if len(content) > 500 else content)
        else:
            print("⚠️ No pages found, please check the Notion Integration configuration")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("\n💡 Tips:")
        print("  1. Make sure you have created an Integration in Notion")
        print("  2. Set the Integration Token as the environment variable NOTION_INTEGRATION_TOKEN")
        print("  3. Ensure the Integration has read permissions for the pages")