import json
import os
import sys
import time

from bs4 import BeautifulSoup
import requests


BOOKMARK_JSON = "bookmarks.json"
output_txt = "arxiv_links.txt"  # 用于保存其中 arxiv 链接的文件


def iter_bookmark_urls(node):
    """递归遍历 Edge Bookmarks JSON 节点，yield 出所有 url。

    Edge 的节点一般有：
      - type == "folder" + children
      - type == "url" + url
    """
    if isinstance(node, dict):
        ntype = node.get("type")
        if ntype == "url" and "url" in node:
            yield node["url"]
        # folder
        for child in node.get("children", []):
            yield from iter_bookmark_urls(child)
    elif isinstance(node, list):
        for item in node:
            yield from iter_bookmark_urls(item)


# 如果 arxiv_links.txt 已存在则跳过提取
if os.path.exists(output_txt):
    print(f"{output_txt} 已存在，跳过提取。")
else:
    if not os.path.exists(BOOKMARK_JSON):
        print(f"❌ 未找到 {BOOKMARK_JSON}，请先执行：")
        print(r'cp "$env:LOCALAPPDATA\Microsoft\Edge\User Data\Default\Bookmarks" .\bookmarks.json')
        sys.exit(1)

    print(f"{output_txt} 不存在，将从 {BOOKMARK_JSON} 提取 arxiv 链接。")

    with open(BOOKMARK_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    # roots 下常见：bookmark_bar / other / synced
    roots = data.get("roots", {})
    all_urls = []
    for key in ("bookmark_bar", "other", "synced"):
        if key in roots:
            all_urls.extend(iter_bookmark_urls(roots[key]))

    # 过滤 arxiv abs 链接、去重、排序
    arxiv_urls = sorted({u for u in all_urls if isinstance(u, str) and "arxiv.org/abs/" in u})

    with open(output_txt, "w", encoding="utf-8") as f:
        for url in arxiv_urls:
            f.write(url + "\n")

    print(f"提取完成，共 {len(arxiv_urls)} 条链接，已保存至 {output_txt}")


input_file = "arxiv_links.txt"  # 保存arxiv链接的文件
output_file = "arxiv_published.txt"  # 用于保存已发表的链接
failed_file = "arxiv_failed.txt"  # 用于保存访问失败的链接
urls_to_check = []

# 若果存在 arxiv_failed.txt，只需要访问失败的链接是否已发表
try:
    with open(failed_file, "r", encoding="utf-8") as f:
        urls_to_check = [line.strip() for line in f if line.strip()]
    print(f"发现 {len(urls_to_check)} 条失败链接，将检查它们是否已发表。")
except FileNotFoundError:
    print(f"{failed_file} 不存在，将检查 {input_file} 中的所有链接。")
    with open(input_file, "r", encoding="utf-8") as f:
        urls_to_check = [line.strip() for line in f if line.strip()]

published = []
failed = []

for i, url in enumerate(urls_to_check, 1):
    print(f"[{i}/{len(urls_to_check)}] 检查：{url}")
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        if soup.find(string=lambda text: text and "Related DOI" in text):
            published.append(url)
            print("✅ 已发表")
        else:
            print("❌ 未发现 Related DOI")
    except Exception as e:
        print(f"⚠️ 访问失败：{e}")
        failed.append(url)
    time.sleep(0.5)  # 避免频繁请求

# 保存结果
with open(output_file, "a", encoding="utf-8") as f:
    for url in published:
        f.write(url + "\n")

with open(failed_file, "w", encoding="utf-8") as f:
    for url in failed:
        f.write(url + "\n")

print(f"\n完成：成功 {len(published)} 条，失败 {len(failed)} 条，结果已写入 {output_file} 和 {failed_file}")
