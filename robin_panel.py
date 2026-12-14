import json
from pathlib import Path

import streamlit as st
import robin_skills as robin


def render():
    st.title("Robin 检查工具")
    st.caption("文件由运行此页面的服务器处理，不调用模型。含隐私资料时请在本机运行。每份文件限 16 MiB。")
    mode = st.radio("检查内容", ["CSV 数据", "Word 结构", "两版 Word 对比"], horizontal=True)
    csv_mode = mode == "CSV 数据"
    pair = mode == "两版 Word 对比"
    demo = csv_mode and st.checkbox("使用示例数据")
    other = None
    if demo:
        source = (Path(__file__).parent / "Robin-Skills/examples/quarters.csv").read_bytes()
        st.code(source.decode(), language="text")
    else:
        upload = st.file_uploader("原版" if pair else "选择文件",
                                  type=["csv" if csv_mode else "docx"], key=mode)
        source = upload.getvalue() if upload else None
    if pair:
        other = st.file_uploader("新版", type=["docx"])
    if csv_mode:
        encoding = st.selectbox("文件编码", ["utf-8-sig", "gb18030"])
    if source is None or (pair and other is None):
        return
    try:
        if csv_mode:
            report = robin.data(source, encoding)
            metrics = {"数据记录": "rows", "空值": "missing", "重复记录": "duplicate_rows",
                       "列数异常": "bad_width"}
        elif pair:
            report = robin.compare(source, other.getvalue())
            metrics = {"变动区间": "changed_blocks", "移除图片": "removed_images",
                       "新增图片": "added_images"}
        else:
            report = robin.inspect(source)
            metrics = {"段落": "paragraphs", "表格": "tables", "图片": "images"}
    except robin.ERRORS:
        st.error("读取失败。请检查文件格式、大小和编码，旧版 Word 文件需另存为 .docx。")
        return
    for col, (label, key) in zip(st.columns(len(metrics)), metrics.items()):
        col.metric(label, report[key])
    if csv_mode:
        st.caption("记录从表头 1 开始。列数异常的记录单独列出，不计入空值和重复统计。各类位置最多列出 20 例。")
        for key, label in [("invalid_headers", "空白或重名的表头列"), ("empty_cells", "空值 [记录, 列]"),
                           ("duplicate_pairs", "重复 [本条, 首次]"), ("bad_records", "列数异常记录")]:
            if report[key]:
                st.warning(f"{label} · {report[key]}")
    else:
        st.caption("段落从 1 开始，含表格内部段落。只核对正文结构，分页、直接字体格式和页眉页脚需另行查看。")
        if pair:
            for item in report["changes"]:
                st.text(f'原版 {item["before"]} → 新版 {item["after"]}')
            st.caption("展示前 50 处闭区间，空列表表示该版无对应段落。图片重新编码也会产生差异。")
        elif report["heading_jumps"]:
            st.warning(f'疑似标题跳级的段落 · {report["heading_jumps"]}')
    with st.expander("完整检查结果"):
        st.json(report)
    st.download_button("下载 JSON 报告", json.dumps(report, ensure_ascii=False, indent=2),
                       "robin-report.json", "application/json")
