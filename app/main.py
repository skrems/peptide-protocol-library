from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from .db import get_conn, DB_PATH

app = FastAPI(title="Peptide Protocol Local App")

@app.get("/healthz")
def healthz():
    return {"ok": True}

def esc(x):
    return "" if x is None else str(x).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def page(title, body):
    return f'''
    <!doctype html>
    <html>
    <head>
      <meta charset="utf-8">
      <title>{esc(title)}</title>
      <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, Arial, sans-serif; margin: 32px; max-width: 1180px; line-height: 1.35; }}
        table {{ border-collapse: collapse; width: 100%; margin: 16px 0; font-size: 14px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; vertical-align: top; }}
        th {{ background: #f4f4f4; text-align: left; }}
        .nav a {{ margin-right: 16px; }}
        .muted {{ color: #666; }}
        .card {{ border: 1px solid #ddd; border-radius: 10px; padding: 16px; margin: 16px 0; }}
        code {{ background: #f4f4f4; padding: 2px 4px; border-radius: 4px; }}
      </style>
    </head>
    <body>
      <div class="nav">
        <a href="/">Protocols</a>
        <a href="/sources">Indexed Sources</a>
      </div>
      <h1>{esc(title)}</h1>
      {body}
    </body>
    </html>
    '''

@app.get("/", response_class=HTMLResponse)
def home():
    if not DB_PATH.exists():
        return page("Database not initialized", "<p>Run <code>python3 init_db.py</code> first.</p>")

    with get_conn() as conn:
        rows = conn.execute('''
            SELECT pr.id, p.name AS peptide_name, pr.protocol_name, pr.vial_strength,
                   pr.route, pr.typical_range, pr.cycle_length, COUNT(ps.id) AS step_count
            FROM protocols pr
            JOIN peptides p ON p.id = pr.peptide_id
            LEFT JOIN protocol_steps ps ON ps.protocol_id = pr.id
            GROUP BY pr.id
            ORDER BY p.name, pr.protocol_name
        ''').fetchall()

    body = "<table><tr><th>Peptide</th><th>Protocol</th><th>Vial</th><th>Route</th><th>Range</th><th>Cycle</th><th>Steps</th></tr>"
    for r in rows:
        body += f'''
        <tr>
          <td>{esc(r['peptide_name'])}</td>
          <td><a href="/protocol/{r['id']}">{esc(r['protocol_name'])}</a></td>
          <td>{esc(r['vial_strength'])}</td>
          <td>{esc(r['route'])}</td>
          <td>{esc(r['typical_range'])}</td>
          <td>{esc(r['cycle_length'])}</td>
          <td>{r['step_count']}</td>
        </tr>
        '''
    body += "</table>"
    return page("Protocols", body)

@app.get("/protocol/{protocol_id}", response_class=HTMLResponse)
def protocol_detail(protocol_id: int):
    with get_conn() as conn:
        pr = conn.execute('''
            SELECT pr.*, p.name AS peptide_name, p.aliases, p.category, p.summary
            FROM protocols pr
            JOIN peptides p ON p.id = pr.peptide_id
            WHERE pr.id = ?
        ''', (protocol_id,)).fetchone()

        steps = conn.execute("SELECT * FROM protocol_steps WHERE protocol_id = ? ORDER BY step_order", (protocol_id,)).fetchall()
        recons = conn.execute("SELECT * FROM reconstitution WHERE protocol_id = ?", (protocol_id,)).fetchall()
        supplies = conn.execute("SELECT * FROM supplies WHERE protocol_id = ? ORDER BY item, duration", (protocol_id,)).fetchall()
        sections = conn.execute("SELECT * FROM protocol_sections WHERE protocol_id = ? ORDER BY id", (protocol_id,)).fetchall()

    if not pr:
        return page("Not found", "<p>Protocol not found.</p>")

    body = f'''
    <div class="card">
      <p><b>Peptide:</b> {esc(pr['peptide_name'])}</p>
      <p><b>Aliases:</b> {esc(pr['aliases'])}</p>
      <p><b>Category:</b> {esc(pr['category'])}</p>
      <p><b>Summary:</b> {esc(pr['summary'])}</p>
      <p><b>Vial:</b> {esc(pr['vial_strength'])}</p>
      <p><b>Route:</b> {esc(pr['route'])}</p>
      <p><b>Typical range:</b> {esc(pr['typical_range'])}</p>
      <p><b>Frequency:</b> {esc(pr['frequency'])}</p>
      <p><b>Cycle:</b> {esc(pr['cycle_length'])}</p>
      <p><b>Timing:</b> {esc(pr['timing'])}</p>
      <p><b>Rest:</b> {esc(pr['rest_period'])}</p>
      <p><b>Goal:</b> {esc(pr['goal'])}</p>
      <p class="muted"><b>Disclaimer:</b> {esc(pr['disclaimer'])}</p>
    </div>
    '''

    body += "<h2>Dosing Steps</h2><table><tr><th>#</th><th>Weeks</th><th>Dose</th><th>Units</th><th>mL</th><th>Frequency</th><th>Timing</th><th>Duration</th><th>Rest</th><th>Notes</th></tr>"
    for s in steps:
        body += f'''
        <tr>
          <td>{s['step_order']}</td>
          <td>{esc(s['week_range'])}</td>
          <td>{esc(s['dose'])} {esc(s['dose_unit'])} {("("+esc(s['dose_mg'])+" mg)") if s['dose_mg'] else ""}</td>
          <td>{esc(s['units'])}</td>
          <td>{esc(s['ml'])}</td>
          <td>{esc(s['frequency'])}</td>
          <td>{esc(s['timing'])}</td>
          <td>{esc(s['duration'])}</td>
          <td>{esc(s['rest_period'])}</td>
          <td>{esc(s['notes'])}</td>
        </tr>
        '''
    body += "</table>"

    body += "<h2>Reconstitution</h2><table><tr><th>Vial</th><th>Diluent</th><th>Concentration</th><th>mcg/unit</th><th>mg/unit</th><th>Instructions</th><th>Storage</th></tr>"
    for r in recons:
        body += f'''
        <tr>
          <td>{r['vial_amount']} {esc(r['vial_unit'])}</td>
          <td>{r['diluent_ml']} mL</td>
          <td>{r['concentration_mg_per_ml']} mg/mL</td>
          <td>{r['mcg_per_unit']}</td>
          <td>{r['mg_per_unit']}</td>
          <td>{esc(r['instructions'])}</td>
          <td>{esc(r['storage_notes'])}</td>
        </tr>
        '''
    body += "</table>"

    body += "<h2>Supplies</h2><table><tr><th>Item</th><th>Duration</th><th>Quantity</th><th>Notes</th></tr>"
    for s in supplies:
        body += f"<tr><td>{esc(s['item'])}</td><td>{esc(s['duration'])}</td><td>{esc(s['quantity'])}</td><td>{esc(s['notes'])}</td></tr>"
    body += "</table>"

    body += "<h2>Notes / Sections</h2>"
    for sec in sections:
        body += f"<div class='card'><h3>{esc(sec['section_name'])}</h3><p>{esc(sec['section_text']).replace(chr(10), '<br>')}</p></div>"

    return page(pr["protocol_name"], body)

@app.get("/sources", response_class=HTMLResponse)
def sources():
    with get_conn() as conn:
        rows = conn.execute("SELECT url, title, h1, snippet, indexed_at FROM source_pages ORDER BY indexed_at DESC LIMIT 200").fetchall()

    body = "<p class='muted'>Public metadata index only.</p><table><tr><th>Title</th><th>URL</th><th>H1</th><th>Snippet</th><th>Indexed</th></tr>"
    for r in rows:
        body += f"<tr><td>{esc(r['title'])}</td><td><a href='{esc(r['url'])}'>{esc(r['url'])}</a></td><td>{esc(r['h1'])}</td><td>{esc(r['snippet'])}</td><td>{esc(r['indexed_at'])}</td></tr>"
    body += "</table>"
    return page("Indexed Sources", body)
