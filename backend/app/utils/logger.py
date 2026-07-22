"""日志记录器 - Python 标准库 logging + 按天切割"""

import os
import logging
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime


def setup_logger(name: str = "knowledge_base", log_dir: str = "data/logs"):
    """配置日志记录器"""
    os.makedirs(log_dir, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # 控制台输出
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    # 文件输出（按天切割）
    file_handler = TimedRotatingFileHandler(
        filename=os.path.join(log_dir, "system.log"),
        when="midnight",
        interval=1,
        backupCount=30,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)
    file_format = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    )
    file_handler.setFormatter(file_format)
    logger.addHandler(file_handler)

    return logger


# 全局日志实例
logger = setup_logger()
