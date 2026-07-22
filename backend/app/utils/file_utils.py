"""文件读写工具"""

import json
import os


class FileUtils:
    """文件工具类 - JSON Lines 读写"""

    @staticmethod
    def read_json_lines(file_path: str) -> list:
        """读取 JSON Lines 文件，返回列表"""
        if not os.path.exists(file_path):
            return []
        results = []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            results.append(json.loads(line))
                        except json.JSONDecodeError:
                            continue
        except Exception:
            return []
        return results

    @staticmethod
    def append_json_line(file_path: str, data: dict):
        """追加一行 JSON 到文件"""
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

    @staticmethod
    def delete_json_line(file_path: str, log_id: str) -> bool:
        """从 JSON Lines 文件中删除指定 id 的行"""
        if not os.path.exists(file_path):
            return False
        lines = []
        found = False
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        item = json.loads(line)
                        if item.get("id") == log_id:
                            found = True
                            continue
                        lines.append(line)
                    except json.JSONDecodeError:
                        lines.append(line)
        if found:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        return found
