"""
Text search tool for finding content within text
"""
import re
from typing import Dict, Any, List
from .base import SimpleTool


class SearchTextTool(SimpleTool):
    """Tool for searching text content with various options"""

    def __init__(self):
        super().__init__(
            name="search_text",
            description="Search for text patterns within content with case-insensitive matching and regex support"
        )

    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute text search"""
        try:
            text = kwargs.get("text", "")
            query = kwargs.get("query", "")
            case_sensitive = kwargs.get("case_sensitive", False)
            use_regex = kwargs.get("use_regex", False)
            max_results = kwargs.get("max_results", 10)

            if not text:
                return {
                    "success": False,
                    "error": "No text provided to search"
                }

            if not query:
                return {
                    "success": False,
                    "error": "No search query provided"
                }

            matches = []
            lines = text.split('\n')

            try:
                if use_regex:
                    # Use regex search
                    flags = 0 if case_sensitive else re.IGNORECASE
                    pattern = re.compile(query, flags)

                    for i, line in enumerate(lines):
                        regex_matches = pattern.finditer(line)
                        for match in regex_matches:
                            matches.append({
                                "line_number": i + 1,
                                "content": line.strip(),
                                "match_start": match.start(),
                                "match_end": match.end(),
                                "matched_text": match.group()
                            })
                            if len(matches) >= max_results:
                                break
                        if len(matches) >= max_results:
                            break
                else:
                    # Simple text search
                    search_text = text if case_sensitive else text.lower()
                    search_query = query if case_sensitive else query.lower()

                    for i, line in enumerate(lines):
                        search_line = line if case_sensitive else line.lower()
                        if search_query in search_line:
                            # Find all occurrences in the line
                            start = 0
                            while True:
                                pos = search_line.find(search_query, start)
                                if pos == -1:
                                    break
                                matches.append({
                                    "line_number": i + 1,
                                    "content": line.strip(),
                                    "match_start": pos,
                                    "match_end": pos + len(query),
                                    "matched_text": line[pos:pos + len(query)]
                                })
                                start = pos + 1
                                if len(matches) >= max_results:
                                    break
                            if len(matches) >= max_results:
                                break

                return {
                    "success": True,
                    "query": query,
                    "case_sensitive": case_sensitive,
                    "use_regex": use_regex,
                    "total_matches": len(matches),
                    "matches": matches,
                    "truncated": len(matches) >= max_results
                }

            except re.error as e:
                return {
                    "success": False,
                    "error": f"Invalid regex pattern: {str(e)}"
                }

        except Exception as e:
            return {
                "success": False,
                "error": f"Search error: {str(e)}"
            }