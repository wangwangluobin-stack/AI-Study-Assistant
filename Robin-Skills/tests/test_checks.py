import io
import json
import subprocess
import sys
import base64

import pytest
from docx import Document
import robin_skills as r


def word(value="100", picture=True):
    doc = Document()
    doc.add_heading("结果", 2)
    doc.add_table(rows=1, cols=1).cell(0, 0).text = value
    if picture:
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aRxkAAAAASUVORK5CYII=")
        doc.add_picture(io.BytesIO(png))
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()


def test_structure():
    info = r.inspect(word())
    assert info["heading_jumps"] == [1]
    assert info["tables"] == info["images"] == 1


def test_identical():
    doc = word()
    assert r.compare(doc, doc)["changed_blocks"] == 0


def test_table_edit():
    assert r.compare(word(), word("101"))["changes"][0]["before"] == [2, 2]


def test_removed():
    assert r.compare(word(), word(picture=False))["removed_images"] == 1


def test_csv():
    result = r.data('a,b\n"1\n2",\n3,4\n3,4\n9\n'.encode())
    assert result["duplicate_pairs"] == [[4, 3]]
    assert result["empty_cells"] == [[2, 2]]
    assert result["bad_records"] == [5]


@pytest.mark.parametrize("encoding", ["gb18030", "utf-8-sig"])
def test_headers(encoding):
    assert r.data("数,数,\n1,2,3".encode(encoding), encoding)["invalid_headers"] == [1, 2, 3]


@pytest.mark.parametrize("check", [r.inspect, r.data])
def test_empty(check):
    with pytest.raises(r.ERRORS):
        check(b"")


def test_cli(tmp_path):
    path = tmp_path / "实验 报告.docx"
    raw = word()
    path.write_bytes(raw)
    result = subprocess.check_output([sys.executable, "-m", "robin_skills", "inspect", str(path)])
    assert json.loads(result)["images"] == 1
    assert path.read_bytes() == raw
