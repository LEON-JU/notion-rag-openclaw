"""
Notion 客户端模块
直接使用 Notion API（不通过 MCP）
"""
import requests
import time
from typing import List, Dict, Any, Optional
from src.config import Config


class NotionClient:
    """Notion API 客户端"""

    def __init__(self, integration_token: Optional[str] = None, api_url: Optional[str] = None):
        """
        初始化 Notion 客户端

        Args:
            integration_token: Integration Token（默认从配置读取）
            api_url: API URL（默认从配置读取）
        """
        self.api_key = integration_token or Config.NOTION_INTEGRATION_TOKEN
        self.api_url = api_url or Config.NOTION_API_URL

        if not self.api_key:
            raise ValueError("Notion Integration Token 未设置，请设置 NOTION_INTEGRATION_TOKEN 环境变量")

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        }

    def _request(self, method: str, endpoint: str, data: dict = None) -> Dict[str, Any]:
        """
        发送 HTTP 请求

        Args:
            method: HTTP 方法
            endpoint: API 端点
            data: 请求数据

        Returns:
            响应 JSON
        """
        url = f"{self.api_url}/{endpoint}"
        response = requests.request(method, url, headers=self.headers, json=data)

        if response.status_code == 429:
            # 速率限制，等待后重试
            retry_after = int(response.headers.get("Retry-After", 1))
            print(f"⏳ 速率限制，等待 {retry_after} 秒...")
            time.sleep(retry_after)
            return self._request(method, endpoint, data)

        response.raise_for_status()
        return response.json()

    def search_pages(self, query: str = "") -> List[Dict[str, Any]]:
        """
        搜索页面

        Args:
            query: 搜索查询（空字符串返回所有）

        Returns:
            页面列表
        """
        data = {}
        if query:
            data["query"] = query

        response = self._request("POST", "search", data)
        results = response.get("results", [])
        pages = [r for r in results if r.get("object") == "page"]

        print(f"🔍 找到 {len(pages)} 个页面")
        return pages

    def get_page(self, page_id: str) -> Dict[str, Any]:
        """
        获取页面信息

        Args:
            page_id: 页面 ID

        Returns:
            页面信息
        """
        return self._request("GET", f"pages/{page_id}")

    def get_page_title(self, page: Dict[str, Any]) -> str:
        """
        获取页面标题

        Args:
            page: 页面对象

        Returns:
            标题
        """
        title = ""
        title_prop = page.get("properties", {}).get("title", {})

        if title_prop.get("type") == "title":
            title_parts = title_prop.get("title", [])
            if title_parts:
                title = title_parts[0].get("plain_text", "无标题")

        return title or "无标题"

    def get_page_content(self, page_id: str) -> str:
        """
        获取页面内容（递归提取所有块）

        Args:
            page_id: 页面 ID

        Returns:
            页面文本内容
        """
        blocks = self.get_blocks(page_id)
        content = self._extract_text_from_blocks(blocks)
        return content

    def get_blocks(self, block_id: str, start_cursor: str = None) -> List[Dict[str, Any]]:
        """
        获取块的子块

        Args:
            block_id: 块 ID
            start_cursor: 分页游标

        Returns:
            块列表
        """
        url = f"blocks/{block_id}/children"
        if start_cursor:
            url += f"?start_cursor={start_cursor}"

        response = self._request("GET", url)
        blocks = response.get("results", [])

        # 递归获取子块
        for block in blocks:
            if block.get("has_children"):
                child_blocks = self.get_blocks(block["id"])
                block["children"] = child_blocks

        return blocks

    def _extract_text_from_blocks(self, blocks: List[Dict[str, Any]]) -> str:
        """
        从块中提取文本

        Args:
            blocks: 块列表

        Returns:
            提取的文本
        """
        text_parts = []

        for block in blocks:
            block_type = block.get("type")

            # 提取文本内容
            if block_type in ["paragraph", "heading_1", "heading_2", "heading_3", "bulleted_list_item", "numbered_list_item", "quote", "to_do"]:
                content = block.get(block_type, {})
                rich_text = content.get("rich_text", [])

                for rt in rich_text:
                    if rt.get("type") == "text":
                        text_parts.append(rt["text"]["content"])

                # 处理子块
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
        获取页面 URL

        Args:
            page_id: 页面 ID

        Returns:
            页面 URL
        """
        return f"https://notion.so/{page_id.replace('-', '')}"


if __name__ == "__main__":
    # 测试 Notion 客户端
    print("🧪 测试 Notion 客户端...")

    try:
        client = NotionClient()

        # 搜索页面
        print("\n📄 搜索页面...")
        pages = client.search_pages()

        if pages:
            print(f"✅ 找到 {len(pages)} 个页面\n")

            # 获取第一个页面的内容
            page = pages[0]
            page_id = page["id"]
            title = client.get_page_title(page)

            print(f"📖 页面标题: {title}")
            print(f"🔗 页面链接: {client.get_page_url(page_id)}")

            content = client.get_page_content(page_id)
            print(f"\n📝 页面内容 ({len(content)} 字符):")
            print(content[:500] + "..." if len(content) > 500 else content)
        else:
            print("⚠️ 未找到任何页面，请检查 Notion Integration 配置")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        print("\n💡 提示:")
        print("  1. 确保已在 Notion 中创建 Integration")
        print("  2. 将 Integration Token 设置为环境变量 NOTION_INTEGRATION_TOKEN")
        print("  3. 确保 Integration 对页面有读取权限")
