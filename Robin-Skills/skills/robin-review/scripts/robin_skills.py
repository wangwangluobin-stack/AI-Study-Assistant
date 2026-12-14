"""Read-only report checks. Python 3.10+."""
import argparse
import csv
import io
import json
import posixpath
import sys
import zlib
import zipfile
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from pathlib import Path

from defusedxml import ElementTree as ET
from defusedxml.common import DefusedXmlException

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
LIMIT = 16 * 1024**2


def read(source):
    if isinstance(source, bytes):
        content = source
    else:
        with Path(source).open("rb") as handle:
            content = handle.read(LIMIT + 1)
    if len(content) > LIMIT:
        raise ValueError("文件超过 16 MiB")
    return content


def data(source, encoding="utf-8-sig"):
    text = read(source).decode(encoding)
    if "\x00" in text:
        raise ValueError("请导出为 UTF-8 CSV")
    rows = csv.reader(io.StringIO(text, newline=""), strict=True)
    names = [v.strip() for v in next(rows, [])]
    if not names or len(names) > 512:
        raise ValueError("表头应有 1 至 512 列")
    missing = [0] * len(names)
    seen = {}
    duplicates, widths, blanks = [], [], []
    count = cells = 0
    for index, row in enumerate(rows, 2):
        count += 1
        cells += len(row)
        if count > 100000 or cells > 2000000:
            raise ValueError("最多支持 10 万条记录、200 万个单元格")
        if len(row) != len(names):
            widths.append(index)
            continue
        values = tuple(v.strip() for v in row)
        if values in seen:
            duplicates.append([index, seen[values]])
        else:
            seen[values] = index
        for j, value in enumerate(values):
            if not value:
                missing[j] += 1
                if len(blanks) < 20:
                    blanks.append([index, j + 1])
    return dict(rows=count, columns=len(names), duplicate_rows=len(duplicates),
                duplicate_pairs=duplicates[:20], bad_width=len(widths),
                bad_records=widths[:20], missing=sum(missing), empty_cells=blanks,
                invalid_headers=[i for i, n in enumerate(names, 1)
                                 if not n or names.count(n) > 1],
                fields=[dict(name=n, missing=m) for n, m in zip(names, missing)])


def _word(source):
    with zipfile.ZipFile(io.BytesIO(read(source))) as z:
        if len(z.filelist) > 3000 or sum(i.file_size for i in z.filelist) > 64*1024**2:
            raise ValueError("DOCX 解压后过大或部件过多")

        def xml(path):
            if z.getinfo(path).file_size > 8*1024**2:
                raise ValueError("XML 部件超过 8 MiB")
            return ET.fromstring(z.read(path), forbid_dtd=True)

        body = xml("word/document.xml").find(W + "body")
        if body is None:
            raise ValueError("不支持此 Word 格式")
        links = "word/_rels/document.xml.rels"
        targets = {e.get("Id"): e.get("Target") for e in xml(links)
                   if e.get("TargetMode") != "External"} if links in z.namelist() else {}
        styles = {}
        if "word/styles.xml" in z.namelist():
            for style in xml("word/styles.xml").iter(W + "style"):
                name = style.find(W + "name")
                if name is not None:
                    styles[style.get(W + "styleId")] = name.get(W + "val", "")
        paragraphs, jumps, pictures = [], [], []
        previous = unresolved = 0
        cache = {}
        for i, p in enumerate(body.iter(W + "p"), 1):
            if i > 20000:
                raise ValueError("最多支持两万段")
            node = p.find(W + "pPr/" + W + "pStyle")
            key = node.get(W + "val", "") if node is not None else "(default)"
            style = styles.get(key, key)
            tokens = {W+"tab": "\t", W+"br": "\n"}
            text = "".join(tokens.get(t.tag, t.text or "") for t in p.iter()
                           if t.tag == W+"t" or t.tag in tokens)
            paragraphs.append((text, style))
            label = style.lower().replace(" ", "").replace("标题", "heading")
            if label in {f"heading{k}" for k in range(1, 10)}:
                level = int(label[-1])
                if level > previous + 1:
                    jumps.append(i)
                previous = level
            for img in p.iter(A + "blip"):
                target = targets.get(img.get(R + "embed"))
                if not target:
                    unresolved += 1
                    continue
                path = posixpath.normpath(posixpath.join("word", target)).lstrip("/")
                if path not in cache:
                    cache[path] = sha256(z.read(path)).digest()
                pictures.append(cache[path])
        summary = dict(paragraphs=len(paragraphs), tables=len(list(body.iter(W+"tbl"))),
                       images=len(pictures), unresolved_images=unresolved,
                       styles=dict(Counter(s for _, s in paragraphs)), heading_jumps=jumps)
        return summary, paragraphs, pictures


def inspect(source):
    return _word(source)[0]


def compare(original, revised):
    old, a, x = _word(original)
    new, b, y = _word(revised)
    changes = []
    for op, i, j, k, m in SequenceMatcher(None, a, b).get_opcodes():
        if op != "equal":
            changes.append(dict(operation=op, before=[i+1, j] if i < j else [],
                                after=[k+1, m] if k < m else []))
    return dict(before=old, after=new, changed_blocks=len(changes), changes=changes[:50],
                removed_images=sum((Counter(x)-Counter(y)).values()),
                added_images=sum((Counter(y)-Counter(x)).values()), image_sequence_changed=x != y)


ERRORS = (ValueError, OSError, KeyError, RuntimeError, zipfile.BadZipFile, csv.Error,
          ET.ParseError, DefusedXmlException, EOFError, zlib.error)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="task", required=True)
    for cmd in ("inspect", "compare", "data"):
        sub = subs.add_parser(cmd)
        sub.add_argument("file")
        if cmd == "compare":
            sub.add_argument("revised")
        if cmd == "data":
            sub.add_argument("--encoding", choices=("utf-8-sig", "gb18030"), default="utf-8-sig")
    args = parser.parse_args()
    try:
        if args.task == "data":
            result = data(args.file, args.encoding)
        elif args.task == "compare":
            result = compare(args.file, args.revised)
        else:
            result = inspect(args.file)
    except ERRORS as exc:
        parser.error(f"请检查文件格式或编码 / Invalid input ({type(exc).__name__}): {exc}")
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2)+"\n").encode())


if __name__ == "__main__":
    main()
