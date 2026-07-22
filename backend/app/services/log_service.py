"""日志查询服务"""

import os
import json
from typing import Optional
from datetime import datetime
from collections import Counter

from app.utils.file_utils import FileUtils


class LogService:
    """日志查询服务"""

    def __init__(self):
        self.file_utils = FileUtils()
        self.log_dir = "data/logs"
        os.makedirs(self.log_dir, exist_ok=True)

    def log_operation(self, user_id: str, username: str, action: str,
                      target: str, detail: str = "", ip_address: str = ""):
        """记录操作日志"""
        log_entry = {
            "id": f"op_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            "user_id": user_id,
            "username": username,
            "action": action,
            "target": target,
            "detail": detail,
            "ip_address": ip_address,
            "created_at": datetime.now().isoformat(),
        }
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = os.path.join(self.log_dir, f"operation_{today}.jsonl")
        self.file_utils.append_json_line(log_file, log_entry)

    def get_operations(self, page: int = 1, page_size: int = 20,
                       action: str = None, user_id: str = None,
                       start_date: str = None, end_date: str = None) -> dict:
        """查询操作日志"""
        # 读取所有操作日志文件
        all_logs = []
        if os.path.exists(self.log_dir):
            for fname in os.listdir(self.log_dir):
                if fname.startswith("operation_") and fname.endswith(".jsonl"):
                    fpath = os.path.join(self.log_dir, fname)
                    all_logs.extend(self.file_utils.read_json_lines(fpath))

        # 筛选
        if action:
            all_logs = [l for l in all_logs if l.get("action") == action]
        if user_id:
            all_logs = [l for l in all_logs if l.get("user_id") == user_id]
        if start_date:
            all_logs = [l for l in all_logs if l.get("created_at", "") >= start_date]
        if end_date:
            all_logs = [l for l in all_logs if l.get("created_at", "") <= end_date]

        all_logs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        total = len(all_logs)
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "items": all_logs[start:end],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def get_queries(self, page: int = 1, page_size: int = 20,
                    user_id: str = None) -> dict:
        """查询问答日志"""
        all_logs = self.file_utils.read_json_lines("data/logs/query_log.jsonl")
        if user_id:
            all_logs = [l for l in all_logs if l.get("user_id") == user_id]

        all_logs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        total = len(all_logs)
        start = (page - 1) * page_size
        end = start + page_size

        return {
            "items": all_logs[start:end],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    def get_stats(self) -> dict:
        """获取问答统计"""
        all_logs = self.file_utils.read_json_lines("data/logs/query_log.jsonl")

        total_queries = len(all_logs)
        unique_users = len(set(l.get("user_id", "") for l in all_logs if l.get("user_id")))

        # 热词统计
        all_questions = [l.get("question", "") for l in all_logs]
        # 简单统计前10问题
        question_counts = Counter(all_questions)
        top_questions = [
            {"question": q, "count": c}
            for q, c in question_counts.most_common(10)
        ]

        return {
            "total_queries": total_queries,
            "unique_users": unique_users,
            "avg_time_cost": 0,
            "top_questions": top_questions,
        }
