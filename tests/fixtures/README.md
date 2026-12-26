# Synthetic pytest pass/skip fixture

Generated with pytest **9.2.0**:

```sh
python -m pytest tests/fixtures/pytest_pass_skip.py --junitxml=raw.xml
```

Expected result: one passing and one skipped test (exit 0). Pytest is needed only to regenerate the fixture; the core unittest suite only parses the checked-in XML.

Before checking in the report, remove `hostname`, `timestamp`, `time`, `file`, and `line` attributes from every element, replace testcase `classname` with `synthetic`, and replace the skipped element body with `Synthetic optional service disabled`. This retains outcomes while removing local paths and nondeterministic machine data.
