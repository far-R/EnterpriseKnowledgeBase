"""
Embedding 模型加载测试脚本

用法:
    python test_embedding.py               # 测试本地模型
    python test_embedding.py --online      # 测试从 HuggingFace 在线下载
    python test_embedding.py --modelscope  # 测试从 ModelScope 在线下载（国内推荐）
"""

import os
import sys
import time
import argparse

# 先把项目根目录加入 path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 脚本所在目录（backend/）
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# 模型目录（相对于 backend/）
LOCAL_MODEL_PATH = os.path.join(SCRIPT_DIR, "models", "bge-large-zh-v1.5")


def main():
    parser = argparse.ArgumentParser(description="测试 BGE Embedding 模型加载")
    parser.add_argument("--online", action="store_true", help="从 HuggingFace 在线下载测试")
    parser.add_argument("--modelscope", action="store_true", help="从 ModelScope 在线下载测试（国内推荐）")
    args = parser.parse_args()

    print("=" * 60)
    print("BGE Embedding 模型加载测试")
    print("=" * 60)

    # 1. 检查本地模型目录
    if args.online:
        print("\n[1] 模式: 在线下载测试 (HuggingFace)")
        print("    ⚠ 国内网络可能无法直接访问 HuggingFace")
        model_source = "BAAI/bge-large-zh-v1.5"
        model_path = None
    elif args.modelscope:
        print("\n[1] 模式: 在线下载测试 (ModelScope)")
        model_source = "BAAI/bge-large-zh-v1.5"
        model_path = None
    else:
        print("\n[1] 模式: 本地路径加载")
        model_path = LOCAL_MODEL_PATH
        if os.path.isdir(model_path):
            files = os.listdir(model_path)
            print(f"    模型目录: {os.path.abspath(model_path)}")
            print(f"    目录内容 ({len(files)} 项): {files[:10]}{'...' if len(files) > 10 else ''}")
        else:
            print(f"    ⚠ 本地模型目录不存在: {model_path}")
            print(f"    将尝试从 HuggingFace 自动下载...")
            model_path = None
        model_source = model_path or "BAAI/bge-large-zh-v1.5"

    # 2. 加载模型
    print(f"\n[2] 正在加载模型: {model_source}")
    print("    这可能需要一些时间（首次下载约 2GB）...")
    print()

    try:
        from sentence_transformers import SentenceTransformer

        start = time.time()

        if model_path and os.path.isdir(model_path):
            # 从本地加载
            print(f"    加载路径: {os.path.abspath(model_path)}")
            model = SentenceTransformer(model_path)
        elif args.modelscope:
            # 从 ModelScope 下载（国内推荐）
            print("    正在从 ModelScope 下载...")
            try:
                from modelscope import snapshot_download
                model_dir = snapshot_download("BAAI/bge-large-zh-v1.5")
                print(f"    ModelScope 下载完成: {model_dir}")
                model = SentenceTransformer(model_dir)
            except ImportError:
                print("    ⚠ 未安装 modelscope，尝试 pip install modelscope")
                print("    或手动下载: https://modelscope.cn/models/BAAI/bge-large-zh-v1.5")
                sys.exit(1)
        else:
            # 从 HuggingFace 下载
            model = SentenceTransformer("BAAI/bge-large-zh-v1.5")

        elapsed = time.time() - start
        print(f"    ✅ 模型加载成功! 耗时: {elapsed:.2f}s")
    except Exception as e:
        print(f"    ❌ 模型加载失败: {e}")
        print()
        print("建议:")
        print("  1. 从 ModelScope 手动下载: https://modelscope.cn/models/BAAI/bge-large-zh-v1.5")
        print(f"  2. 下载后放入: {os.path.abspath(LOCAL_MODEL_PATH)}")
        sys.exit(1)

    # 3. 测试 Embedding 生成
    print(f"\n[3] 测试文本向量化...")

    test_texts = [
        "企业知识库智能问答系统",
        "员工考勤管理制度",
        "今天天气怎么样",
    ]

    try:
        for text in test_texts:
            start = time.time()
            emb = model.encode(text, normalize_embeddings=True)
            elapsed = time.time() - start
            print(f"    ✅ \"{text}\"")
            print(f"       向量维度: {len(emb)}")
            print(f"       耗时: {elapsed*1000:.1f}ms")
            print(f"       前5个值: {[round(v, 4) for v in emb[:5]]}")

        # 4. 测试批量编码
        print(f"\n[4] 测试批量编码 ({len(test_texts)} 条)...")
        start = time.time()
        embs = model.encode(test_texts, normalize_embeddings=True)
        elapsed = time.time() - start
        print(f"    ✅ 批量编码成功! 耗时: {elapsed*1000:.1f}ms")
        print(f"   输出形状: ({len(embs)}, {len(embs[0])})")

        # 5. 测试语义相似度
        print(f"\n[5] 测试语义相似度...")
        import numpy as np
        emb1 = model.encode("考勤制度", normalize_embeddings=True)
        emb2 = model.encode("员工请假规定", normalize_embeddings=True)
        emb3 = model.encode("食堂菜单", normalize_embeddings=True)

        sim_12 = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        sim_13 = np.dot(emb1, emb3) / (np.linalg.norm(emb1) * np.linalg.norm(emb3))

        print(f"    \"考勤制度\" ↔ \"员工请假规定\": {sim_12:.4f}  (应该较高)")
        print(f"    \"考勤制度\" ↔ \"食堂菜单\":     {sim_13:.4f}  (应该较低)")

        if sim_12 > sim_13:
            print(f"\n    ✅ 语义相似度合理！模型工作正常。")
        else:
            print(f"\n    ⚠ 语义相似度结果异常，请检查模型是否适用。")

    except Exception as e:
        print(f"    ❌ 向量化测试失败: {e}")
        sys.exit(1)

    print()
    print("=" * 60)
    print("全部测试通过！Embedding 模型可以正常使用。")
    print("=" * 60)


if __name__ == "__main__":
    main()
