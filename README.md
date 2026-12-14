# AI Study Assistant

用 Streamlit 管理多轮对话、阅读 PDF 和 Word 资料、生成总结和练习。侧栏的 [Robin 检查工具](Robin-Skills/README.md) 可以单独使用，支持 Word 对比与 CSV 数据检查。

## 在 Windows 上试用

下载并解压当前版本，在包含 app.py 的目录打开 PowerShell，使用 Python 3.10 或更新版本。

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

在左侧选择 **Robin 检查工具 → CSV 数据 → 使用示例数据**，应显示 4 条记录、1 个空值、1 条重复记录。可以下载 JSON 报告。

## 模型问答

在本地项目根目录的 .env 中设置 `DEEPSEEK_API_KEY=你的密钥`，重新启动后选择学习助手。问答与总结功能会把相关内容发给模型服务。请勿提交密钥或个人资料。Robin 检查工具只在运行应用的服务器上处理上传文件。

[English quick start](Robin-Skills/README_EN.md) · [贡献指南](Robin-Skills/CONTRIBUTING.md)
