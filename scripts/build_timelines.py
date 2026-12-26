import json
import os
from pathlib import Path

DATA_DIR = Path("data")
DOCS_DIR = Path("docs")

def generate_markdown(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 1. Google Schema.org JSON-LD opbouwen
    schema_items = []
    for idx, ev in enumerate(data["events"], start=1):
        schema_items.append({
            "@type": "ListItem",
            "position": idx,
            "item": {
                "@type": "Event",
                "name": ev["title"],
                "startDate": ev["date"],
                "description": ev["description"]
            }
        })

    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": data["title"],
        "description": data["description"],
        "itemListElement": schema_items
    }

    # 2. Mermaid-regels en SEO-tekstlijst opbouwen
    mermaid_lines = []
    text_lines = []

    for ev in data["events"]:
        sub = ev.get("sub_timeline", "").strip()
        if sub:
            mermaid_label = f'<a href="../{sub}/">{ev["short_label"]}</a>'
            md_title = f'[{ev["title"]}]({sub}.md)'
        else:
            mermaid_label = ev["short_label"]
            md_title = ev["title"]

        mermaid_lines.append(f'    {ev["year"]} : {mermaid_label}')
        text_lines.append(f'*   **{ev["date"]} – {md_title}:** {ev["description"]}')

    # 3. Volledige Markdown-inhoud samenstellen
    tags_yaml = "\n".join([f"  - {tag}" for tag in data.get("tags", [])])
    
    md_content = f"""---
title: "{data['title']}"
description: "{data['description']}"
tags:
{tags_yaml}
---

<script type="application/ld+json">
{json.dumps(schema, indent=2)}
</script>

# {data['title']}

{data['intro']}

```mermaid
timeline
    title {data.get('mermaid_title', data['title'])}
{chr(10).join(mermaid_lines)}
```

## Key Milestones & Detailed Sub-Timelines

{chr(10).join(text_lines)}
"""
    
    rel_path = json_path.relative_to(DATA_DIR).with_suffix(".md")
    out_path = DOCS_DIR / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md_content)

if __name__ == "__main__":
    for json_file in DATA_DIR.rglob("*.json"):
        generate_markdown(json_file)
