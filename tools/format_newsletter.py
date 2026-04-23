import json
import os
import base64

INPUT_CONTENT = ".tmp/content.json"
INPUT_IMAGE = ".tmp/hero_image.png"
OUTPUT_FILE = ".tmp/newsletter.html"

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{headline}</title>
</head>
<body style="margin:0;padding:0;background-color:#080c14;font-family:'Courier New',Courier,monospace;">
<table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="background-color:#080c14;">
  <tr>
    <td align="center" style="padding:30px 10px;">
      <table role="presentation" cellpadding="0" cellspacing="0" width="600" style="max-width:600px;background-color:#0d1117;border-radius:4px;overflow:hidden;border:1px solid #00ffe7;box-shadow:0 0 40px rgba(0,255,231,0.08);">

        <!-- Header bar -->
        <tr>
          <td style="background-color:#0a0f1a;padding:16px 40px;border-bottom:1px solid #00ffe720;">
            <table role="presentation" cellpadding="0" cellspacing="0" width="100%">
              <tr>
                <td>
                  <p style="margin:0;color:#00ffe7;font-family:'Courier New',Courier,monospace;font-size:11px;letter-spacing:3px;text-transform:uppercase;">&#9632; SIGNAL INCOMING</p>
                </td>
                <td align="right">
                  <p style="margin:0;color:#334155;font-family:'Courier New',Courier,monospace;font-size:10px;letter-spacing:1px;">YOUR NEWSLETTER</p>
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- Hero image -->
        <tr>
          <td style="padding:0;position:relative;">
            <img src="data:image/png;base64,{hero_image_b64}" alt="Hero image" width="600" style="display:block;width:100%;max-width:600px;height:auto;opacity:0.92;">
            <!-- Gradient overlay strip at bottom of image -->
            <div style="height:4px;background:linear-gradient(90deg,#00ffe7,#7c3aed,#00ffe7);font-size:0;line-height:0;">&nbsp;</div>
          </td>
        </tr>

        <!-- Headline block -->
        <tr>
          <td style="padding:40px 40px 0 40px;">
            <p style="margin:0 0 8px 0;font-family:'Courier New',Courier,monospace;font-size:10px;letter-spacing:3px;color:#7c3aed;text-transform:uppercase;">// MAIN DISPATCH</p>
            <h1 style="margin:0 0 14px 0;font-family:Arial,Helvetica,sans-serif;font-size:30px;font-weight:900;line-height:1.25;color:#e2e8f0;letter-spacing:-0.5px;">{headline}</h1>
            <p style="margin:0 0 24px 0;font-family:'Courier New',Courier,monospace;font-size:14px;color:#00ffe7;line-height:1.5;letter-spacing:0.5px;">{subheadline}</p>
            <div style="height:1px;background:linear-gradient(90deg,#00ffe740,transparent);margin:0 0 28px 0;font-size:0;">&nbsp;</div>
            <p style="margin:0 0 36px 0;font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.85;color:#94a3b8;">{intro}</p>
          </td>
        </tr>

        <!-- Key stats -->
        <tr>
          <td style="padding:0 40px 36px 40px;">
            <p style="margin:0 0 14px 0;font-family:'Courier New',Courier,monospace;font-size:10px;letter-spacing:3px;color:#7c3aed;text-transform:uppercase;">// DATA POINTS</p>
            <table role="presentation" cellpadding="0" cellspacing="0" width="100%">
              <tr>
                {stat_cells}
              </tr>
            </table>
          </td>
        </tr>

        <!-- Sections -->
        {sections_html}

        <!-- CTA -->
        <tr>
          <td style="padding:36px 40px 44px 40px;text-align:center;background-color:#0a0f1a;border-top:1px solid #00ffe720;">
            <p style="margin:0 0 24px 0;font-family:Arial,Helvetica,sans-serif;font-size:15px;color:#94a3b8;line-height:1.7;">{cta}</p>
            <a href="#" style="display:inline-block;background-color:transparent;color:#00ffe7;font-family:'Courier New',Courier,monospace;font-size:12px;font-weight:bold;text-decoration:none;padding:14px 36px;border-radius:2px;letter-spacing:2px;text-transform:uppercase;border:1px solid #00ffe7;box-shadow:0 0 12px rgba(0,255,231,0.2);">ACCESS FULL REPORT &rarr;</a>
          </td>
        </tr>

        <!-- Footer -->
        <tr>
          <td style="padding:18px 40px;background-color:#080c14;text-align:center;border-top:1px solid #0d1f2d;">
            <p style="margin:0;font-family:'Courier New',Courier,monospace;font-size:10px;color:#334155;letter-spacing:1px;">TRANSMISSION COMPLETE &nbsp;&#183;&nbsp; <a href="#" style="color:#334155;text-decoration:none;">UNSUBSCRIBE</a></p>
          </td>
        </tr>

      </table>
    </td>
  </tr>
</table>
</body>
</html>
"""

SECTION_TEMPLATE = """\
<tr>
  <td style="padding:0 40px 36px 40px;">
    <p style="margin:0 0 6px 0;font-family:'Courier New',Courier,monospace;font-size:10px;letter-spacing:3px;color:#7c3aed;text-transform:uppercase;">// SECTOR</p>
    <h2 style="margin:0 0 14px 0;font-family:Arial,Helvetica,sans-serif;font-size:19px;font-weight:700;color:#e2e8f0;letter-spacing:0.2px;">{title}</h2>
    <div style="font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.85;color:#94a3b8;">{body_html}</div>
    <div style="height:1px;background:linear-gradient(90deg,#1e293b,transparent);margin:28px 0 0 0;font-size:0;">&nbsp;</div>
  </td>
</tr>"""

STAT_CELL_TEMPLATE = """\
<td width="33%" style="text-align:center;padding:18px 6px;background-color:#0a0f1a;border:1px solid #00ffe720;border-radius:2px;">
  <p style="margin:0;font-family:'Courier New',Courier,monospace;font-size:12px;color:#00ffe7;line-height:1.6;letter-spacing:0.3px;">{stat}</p>
</td>"""


def paragraphs_to_html(text: str) -> str:
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    if len(paras) <= 1:
        paras = [p.strip() for p in text.split("\n") if p.strip()]
    return "".join(f"<p style='margin:0 0 12px 0;'>{p}</p>" for p in paras)


def main():
    if not os.path.exists(INPUT_CONTENT):
        print(f"Error: {INPUT_CONTENT} not found. Run write_content.py first.")
        raise SystemExit(1)
    if not os.path.exists(INPUT_IMAGE):
        print(f"Error: {INPUT_IMAGE} not found. Run generate_hero_image.py first.")
        raise SystemExit(1)

    with open(INPUT_CONTENT, "r", encoding="utf-8") as f:
        content = json.load(f)

    with open(INPUT_IMAGE, "rb") as f:
        hero_b64 = base64.b64encode(f.read()).decode("ascii")

    # Build stat cells (exactly 3, pad with empty if fewer)
    stats = content.get("key_stats", [])[:3]
    while len(stats) < 3:
        stats.append("")
    stat_cells = "\n".join(STAT_CELL_TEMPLATE.format(stat=s) for s in stats)

    # Build section rows
    sections = content.get("sections", [])[:3]
    sections_html = "\n".join(
        SECTION_TEMPLATE.format(
            title=sec.get("title", ""),
            body_html=paragraphs_to_html(sec.get("body", "")),
        )
        for sec in sections
    )

    html = HTML_TEMPLATE.format(
        headline=content.get("headline", ""),
        subheadline=content.get("subheadline", ""),
        intro=content.get("intro", ""),
        hero_image_b64=hero_b64,
        stat_cells=stat_cells,
        sections_html=sections_html,
        cta=content.get("cta", ""),
    )

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Newsletter formatted and saved to {OUTPUT_FILE}")
    print(f"  Open in browser to preview before sending.")


if __name__ == "__main__":
    main()
