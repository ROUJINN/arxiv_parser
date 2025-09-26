import json
import time
from dataclasses import dataclass, field
from datetime import datetime

import requests
import tyro
from lxml import etree, html


@dataclass
class Args:
    write_desired: bool = field(default=True)
    write_all: bool = field(default=False)


# for debug
def print_node_content(node):
    print(etree.tostring(current_node, encoding="unicode").strip())


args = tyro.cli(Args)

# 定义一个浏览器头信息，模拟正常浏览器访问，避免被网站阻止
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

url = "https://arxiv.org/list/cs.CV/recent?skip=0&show=2000"

print(f"正在访问: {url}")
response = requests.get(url, headers=headers, timeout=20)

response.raise_for_status()
print("网页获取成功。")

tree = html.fromstring(response.content)
# with open("arxiv_page.html", "wb") as f:
#     f.write(response.content)

links = tree.xpath("//*[@id='articles']/h3")

day1 = links[1]  # 前一天
day2 = links[2]  ## 前前天

nodes_between = []
current_node = day1.getnext()
paper_info = {}
papers = []
while current_node is not None and current_node != day2:
    # --- 1. 从 dt_node 提取信息 ---
    # 使用 .// 表示从当前节点开始搜索
    if current_node.tag == "dt":
        dt_node = current_node
        # 提取摘要链接和arXiv ID
        # 选择href包含/abs/的<a>标签
        abs_link_node = dt_node.xpath(".//a[contains(@href, '/abs/')]")
        if abs_link_node:
            # 链接在href属性中
            paper_info["abstract_url"] = abs_link_node[0].get("href")
            # ID在文本中，需要清理
            raw_text = abs_link_node[0].text_content().strip()
            paper_info["arxiv_id"] = raw_text.split(":")[-1].strip()

        # 提取PDF链接
        # 选择title为"Download PDF"的<a>标签的href属性
        pdf_link = dt_node.xpath(".//a[@title='Download PDF']/@href")
        paper_info["pdf_url"] = pdf_link[0] if pdf_link else None

        # 提取HTML链接
        html_link = dt_node.xpath(".//a[@title='View HTML']/@href")
        paper_info["html_url"] = html_link[0] if html_link else None

    # --- 2. 从 dd_node 提取信息 ---
    if current_node.tag == "dd":
        dd_node = current_node
        # 提取标题
        # 获取list-title div的全部文本，然后移除"Title:"前缀
        title_text = dd_node.xpath(".//div[@class='list-title mathjax']/text()")
        paper_info["title"] = title_text[0].strip()
        comment_div = dd_node.xpath(".//div[@class='list-comments mathjax']")
        final_comment = ""
        if comment_div:
            # 用来存储最终结果的各个部分
            comment_div = comment_div[0]
            comment_parts = []

            # 使用 ./node() 获取所有直接子节点（包括文本节点和元素节点）
            child_nodes = comment_div.xpath("./node()")

            for node in child_nodes:
                # lxml中，文本节点是字符串类型
                if isinstance(node, str):
                    # 清理并添加文本
                    text = node.strip()
                    if text:  # 确保不是纯空格
                        comment_parts.append(text)

                # 元素节点是 lxml Element 对象
                else:
                    # 如果是 <a> 标签，我们特殊处理
                    if node.tag == "a":
                        text = node.text_content().strip()
                        href = node.get("href", "")  # 安全地获取href属性
                        # 格式化成 "文本 (链接)" 的形式
                        comment_parts.append(f"{text} ({href})")
                    else:
                        # 其他标签（如此处的<span>），只取其文本
                        text = node.text_content().strip()
                        if text:
                            comment_parts.append(text)

            # 将所有部分用空格连接起来
            final_comment = " ".join(comment_parts)
        paper_info["comments"] = final_comment

        # 提取所有作者
        authors = dd_node.xpath(".//div[@class='list-authors']/a/text()")
        paper_info["authors"] = authors if authors else []

        # 提取主要主题
        subjects = dd_node.xpath(
            ".//div[@class='list-subjects']/span[@class='primary-subject']/text()"
        )
        paper_info["subjects"] = subjects[0].strip() if subjects else None

        papers.append(paper_info)
        paper_info = {}

    current_node = current_node.getnext()

for paper_info in papers:
    p_url = paper_info["html_url"]
    time.sleep(3)
    print(f"processing {paper_info['title']} {p_url}")
    if p_url:
        response = requests.get(p_url, headers=headers, timeout=20)
        response.raise_for_status()
        tree = html.fromstring(response.content)
        authors_info = tree.xpath("//span[@class='ltx_personname']//text()")
        authors_str = " ".join(authors_info)
        pos = authors_str.rfind("1")
        if pos != -1:
            affiliation_str = authors_str[pos:].strip()
        else:
            affiliation_str = authors_str
        paper_info["affiliation"] = affiliation_str

    # breakpoint()

if args.write_desired:
    current_time = datetime.now().strftime("%Y%m%d")
    with open(f"arxiv_{current_time}.txt", "a", encoding="utf-8") as f:
        # 把dict paper_info 的内容写入文件
        f.write(f"day : {day1}")
        for paper_info in papers:
            f.write(f"{day1.text}\n")
            json.dump(
                {
                    "title": paper_info["title"],
                    "affiliation": paper_info.get("affiliation", ""),
                    "html_url": paper_info["html_url"],
                    "comments": paper_info["comments"],
                },
                f,
                indent=4,
                ensure_ascii=False,
                sort_keys=False,
            )

if args.write_all:
    current_time = datetime.now().strftime("%Y%m%d")
    with open(f"arxiv_{current_time}.txt", "a", encoding="utf-8") as f:
        # 把dict paper_info 的内容写入文件
        for paper_info in papers:
            f.write("\n")
            json.dump(paper_info, f, indent=4, ensure_ascii=False, sort_keys=False)
