# Robin Skills 0.1.0

From this folder, use Python 3.10+ and run the following commands.

```bash
python -m pip install .
python -m robin_skills data examples/quarters.csv
robin inspect report.docx
robin compare old.docx new.docx
```

The sample contains one blank at record 3, column 2. Record 5 repeats record 4. CSV records include the header. Use --encoding gb18030 for legacy Chinese exports. Wrong-width records are reported separately. Locations are capped at 20 per issue.

DOCX ranges are inclusive, one-based and include table paragraphs. Up to 50 changed blocks are shown. Re-encoded pictures can register as replacements. Verify rendering, headers, footers, tracked changes and direct formatting separately.

Read-only, 16 MiB per input. Exit code zero means processing succeeded. Inspect the JSON for findings. Use trusted files. No API key required. To try the Chinese UI, run pip install -r requirements.txt and streamlit run app.py from the parent application directory.
