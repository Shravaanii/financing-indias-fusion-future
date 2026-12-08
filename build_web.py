"""
Refreshes the data inside the interactive web dashboard (docs/index.html).

Run after model.py:
    python build_web.py

The page keeps its data between the markers /*DATA_START*/ and /*DATA_END*/.
This script replaces that block with the latest data/dashboard.json, so the web
version always shows the same numbers as the model and the Power BI report.
"""

import json
import re

PAGE = "docs/index.html"


def main():
    with open("data/dashboard.json") as f:
        data = json.load(f)
    with open(PAGE, encoding="utf-8") as f:
        html = f.read()

    pattern = re.compile(r"/\*DATA_START\*/.*?/\*DATA_END\*/", re.S)
    if len(pattern.findall(html)) != 1:
        raise SystemExit(f"Expected exactly one data block in {PAGE}")
    block = "/*DATA_START*/" + json.dumps(data, ensure_ascii=False) + "/*DATA_END*/"
    html = pattern.sub(lambda _: block, html)

    with open(PAGE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"{PAGE} updated with the latest model results")


if __name__ == "__main__":
    main()
