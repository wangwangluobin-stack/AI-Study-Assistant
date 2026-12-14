# 如何贡献

请使用合成数据复现问题，在 Issue 中写明系统、Python 版本、命令、预期和实际结果。避免提交个人报告、密钥或带真实列名的日志。

修复前先添加能复现问题的测试，再修改 skills/robin-review/scripts/robin_skills.py。在此目录运行以下命令。

```bash
python -m pip install . pytest python-docx
python -m pytest -q tests
```

修改界面时，在上级应用目录安装 requirements.txt 和 pytest，运行 python -m pytest -q Robin-Skills/tests tests。提交时说明行为变化、限制和第三方来源。新版本应重新安装本地包。
