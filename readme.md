
# ArXiv CS.CV 每日论文抓取脚本

## 项目简介

这个脚本用于自动抓取 arXiv 网站上计算机视觉 (cs.CV) 分类下前一天发布的最新论文信息。

我希望快速的筛选出有用的论文，于是我希望关注作者的单位，代码有没有开源，有没有project page，并一并显示在标题旁边。

此脚本致力于爬取论文的作者的单位，方法是先从 https://arxiv.org/list/cs.CV/recent?skip=0&show=2000 页面获取论文列表，然后对每篇提供 HTML 版本的论文，进一步访问其html页面以抓取作者的单位信息。最终，脚本会将抓取到的信息以 JSON 格式保存到本地文件中。

## IMPORTANT

1. 此Python文件很短，方便修改定制进一步开发。也请参看Python文件了解此脚本的功能和实现逻辑
2. 没有用Arxiv的API，因为有3秒一次的限制，不方便debug
3. 十分欢迎PR增加新功能

## TODO

1. 提取abstract，在abstract中如果检测到链接（一般为project page或者github开源代码的链接），也应该添加到输出内

## 环境准备

在运行此脚本之前，你需要安装一些 Python 库。

```bash
pip install requests lxml tyro
```

## 如何运行

```
python parse.py
```

## 输出说明

脚本运行后会生成一个 `arxiv_YYYYMMDD.txt` 文件。默认文件内容格式如下：

```
Thu, 25 Sep 2025 (showing 95 of 95 entries )
{
    "title": "EditVerse: Unifying Image and Video Editing and Generation with In-Context Learning",
    "affiliation": "1 Adobe Research   2 The Chinese University of Hong Kong   3 Johns Hopkins University",
    "html_url": "https://arxiv.org/html/2509.20360v1",
    "comments": ""
}
{
    "title": "PhysCtrl: Generative Physics for Controllable and Physics-Grounded Video Generation",
    "affiliation": "1 University of Pennsylvania,  2 MIT,  3 HKUST      ∗  equal contribution\n {chenw30,chuhaoc,ymhuang9,jgu32,lingjie.liu}@seas.upenn.edu \n frankdou@mit.edu ;  yuanly@ust.hk \n https://cwchenwang.github.io/physctrl",
    "html_url": "https://arxiv.org/html/2509.20358v1",
    "comments": "Comments: Accepted by NeurIPS 2025. This is the preview version; the camera-ready version is still in preparation"
}
...........................

```
