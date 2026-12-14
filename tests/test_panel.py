from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_offline_demo():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20).run()
    app.sidebar.radio[0].set_value("Robin 检查工具").run()
    app.checkbox[0].check().run()
    assert not app.exception
    assert [m.value for m in app.metric] == ["4", "1", "1", "0"]
    for mode in ["Word 结构", "两版 Word 对比"]:
        app.main.radio[0].set_value(mode).run()
        assert not app.exception


def test_chat_startup(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-placeholder")
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=20).run()
    assert not app.exception
    assert "V2.4" in app.title[0].value
