# Robin Skills · 0.1.0

[English](README_EN.md) · [贡献指南](CONTRIBUTING.md) · [MIT](LICENSE)

提交报告前，核对新版是否少了一张图，或找出统计表里重复的记录。三个命令均只读，输出 UTF-8 JSON，无需模型密钥。可独立复制此目录。

## 快速开始

在本目录执行，要求 Python 3.10+。Windows 也可将 python 换成 py。

```bash
python -m pip install .
python -m robin_skills data examples/quarters.csv
```

示例的第 3 条记录第 2 列为空，第 5 条记录重复第 4 条。表头算第 1 条。

| 命令 | 核对内容 |
| --- | --- |
| `robin inspect report.docx` | 正文段落、表格、图片、段落样式和疑似标题跳级 |
| `robin compare old.docx new.docx` | 文字或段落样式变动区间、图片增减与顺序 |
| `robin data sales.csv --encoding gb18030` | 中文 CSV 的缺失、重复、表头和列数异常，默认 UTF-8 |

## 如何读结果

- Word 段落从 1 开始，含表格内段落。changes 最多展示 50 个区间，两端都包含，空数组代表该版无对应段落。相邻修改可能合并。图片按正文 DrawingML 引用和字节摘要核对，重编码可能被视为替换。unresolved_images 需要人工核对。直接字体格式、旧式图形、页眉页脚、修订和页面布局需另查。
- CSV 使用英文逗号。首尾空格去除后按整行判断重复。空白字段视作缺失，NA 等标记保留。列数错误的记录单列，排除在空值和重复统计外。每类位置最多列出 20 例，带换行的字段仍属同一记录。
- 上限为单文件 16 MiB，Word 解压后 64 MiB、单个读取的 XML 8 MiB、两万段，CSV 十万条数据、512 列、两百万单元格。仅处理可信文件。退出码 0 代表检查完成，是否有问题请读取 JSON。公开反馈前请移除表头等敏感信息。

## 集成

```python
from robin_skills import data, inspect, compare
print(data("examples/quarters.csv")["empty_cells"])
```

在兼容 Agent Skills 的客户端中导入 [robin-review](skills/robin-review/SKILL.md) 所在的整个文件夹。命令行与技能共用同一份脚本。参考 [Agent Skills 规范](https://agentskills.io/specification) 组织文件，用 [defusedxml](https://github.com/tiran/defusedxml) 读取 XML，用 [python-docx](https://github.com/python-openxml/python-docx) 创建测试样本。
