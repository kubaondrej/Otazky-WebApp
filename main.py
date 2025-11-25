import sqlite3
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Ondrova Aplikace")
app.mount("/static", StaticFiles(directory="static", html=True), name="static")
templates = Jinja2Templates(directory="templates")

DB_PATH = "projekt-dtb.db"   
string1="abc"
def query_db(query, params=(), one=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   
    cur = conn.cursor()
    cur.execute(query, params)
    if query.strip().upper().startswith("INSERT") or query.strip().upper().startswith("UPDATE"):
        conn.commit()
        result = cur.lastrowid   
    else:
        result = cur.fetchall() if not one else cur.fetchone()
    conn.close()
    return result

@app.get("/home")
def homepage(request: Request):
    soubor_otazek = query_db("""SELECT
    s.id_souboru,
    s.nazev_souboru,
    s.datum_vytvoreni,
    
    COUNT(o.id_otazky) AS pocet_otazek,
    COALESCE(SUM(o.body), 0) AS celkove_body,
    
    u.jmeno || ' ' || u.prijmeni AS autor_jmeno

FROM soubor_otazek s
LEFT JOIN otazka o ON o.id_souboru = s.id_souboru
LEFT JOIN uzivatel u ON o.vytvoril_uzivatel_id = u.id_uzivatele

GROUP BY s.id_souboru
ORDER BY s.nazev_souboru""")
    return templates.TemplateResponse("kategorie.html", 
    {
        "request": request,
        "soubor_otazek": soubor_otazek
    })

@app.get("/{string1}")
def homepage(request: Request):
    otazky = query_db("""
        SELECT 
    o.id_otazky,
    o.text AS otazka,
    o.typ_otazky,
    o.body,
    s.nazev_souboru,
    od.id_odpovedi,
    od.text AS odpoved,
    od.je_spravna    
FROM otazka o
JOIN soubor_otazek s ON o.id_souboru = s.id_souboru
LEFT JOIN odpoved od ON od.id_otazky = o.id_otazky
ORDER BY o.id_otazky, od.je_spravna DESC;  
    """)
    return templates.TemplateResponse("otazky.html", {
        "request": request,
        "otazky": otazky
    })


@app.get("/db-info")
def info():
    import os
    return {
        "db_soubor": DB_PATH,
        "velikost": f"{os.path.getsize(DB_PATH)/1024:.1f} KB" if os.path.exists(DB_PATH) else "nenalezen",
        "počet_otázek": len(query_db("SELECT id_otazky FROM otazka"))
    }

