import base64
from math import floor, log10
from pathlib import Path

from data import ENGINES, NAME, NBSP, h1, means, sig3

HERE = Path(__file__).resolve().parents[1]
SRC = HERE / "src"
MINUS = "−"
H1_SETS = {"H1-S": "SELECT", "H1-I": "INSERT", "H1-U": "UPDATE"}
EXPECTED = {"H1-S": "IDX szybszy, liczba = ile razy", "H1-I": "IDX wolniejszy, zmiana czasu", "H1-U": "IDX wolniejszy, zmiana czasu"}


def b64(path):
    return base64.b64encode(path.read_bytes()).decode()


def fonts():
    latin = "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD"
    ext = "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF"
    out = []
    for family, prefix, weight in (("Hanken Grotesk", "hanken", "300 800"), ("JetBrains Mono", "jbmono", "400 700")):
        for name, rng in ((f"{prefix}-latin-ext.woff2", ext), (f"{prefix}-latin.woff2", latin)):
            out.append(
                f'@font-face{{font-family:"{family}";font-style:normal;font-weight:{weight};font-display:block;'
                f'src:url(data:font/woff2;base64,{b64(HERE / "fonts" / name)}) format("woff2");unicode-range:{rng}}}'
            )
    (SRC / "01-fonts.part").write_text("\n".join(out) + "\n")


def fixed(value, digits):
    return f"{value:,.{digits}f}".replace(",", NBSP).replace(".", ",")


def times(value):
    return fixed(value, max(0, 2 - floor(log10(float(f"{value:.3g}"))))) + "×"


def percent(ratio):
    change = (ratio - 1) * 100
    sign = MINUS if change < 0 else "+" if change > 0 else ""
    return f"{sign}{fixed(abs(change), 1 if abs(round(change, 2)) >= 10 else 2)}%"


def h1_slide():
    data = h1()
    cells = [c for c in data["cells"] if c["size"] == "L"]
    found = {(c["scenario"], c["engine"]): c for c in cells}
    rows = []
    for name, title in H1_SETS.items():
        names = sorted({c["scenario"] for c in cells if c["set"] == name}, key=lambda s: (s[0] == "J", int(s[1:])))
        rows.append(f'<tr class="grp"><th colspan="5"><b>{name} · {title}</b><span>{EXPECTED[name]}</span></th></tr>')
        for s in names:
            tds = []
            for e in ENGINES:
                c = found.get((s, e))
                if c is None:
                    tds.append('<td class="na">—</td>')
                    continue
                value = times(1 / c["ratio"]) if name == "H1-S" else percent(c["ratio"])
                if not c["holds"]:
                    tds.append(f'<td class="fail">{value}</td>')
                elif c["overlap"]:
                    tds.append(f'<td class="spread">≈&#8239;{value}</td>')
                else:
                    tds.append(f'<td class="ok">{value}</td>')
            rows.append(f"<tr><th>{s}</th>{''.join(tds)}</tr>")
    verdicts = data["verdicts"]
    vt = "".join(
        f'<td class="{"vno" if verdicts[e]["verdict"] == "obalona" else "vyes"}">{verdicts[e]["verdict"]}</td>' for e in ENGINES
    )
    rows.append(f'<tr class="verdict"><th>Werdykt</th>{vt}</tr>')
    head = "".join(f'<th><span class="eng"><i class="mk {e}"></i>{NAME[e]}</span></th>' for e in ENGINES)
    sets = {k: [c for c in cells if c["set"] == k] for k in H1_SETS}
    against = "; ".join(
        " i&nbsp;".join(c["scenario"] for c in cells if c["engine"] == e and not c["holds"]) + f" w&nbsp;{NAME[e]}"
        for e in ENGINES
        if any(c["engine"] == e and not c["holds"] for c in cells)
    )
    count = {k: (sum(1 for c in v if c["holds"]), len(v)) for k, v in sets.items()}
    html = f'''<section class="slide" id="s-h1" data-title="Hipoteza H1" data-section="5.0 · hipoteza H1">
  <div class="req"><span class="r5">5.0 · hipoteza badawcza</span></div>
  <h2 class="rise" style="--i:0">H1 obalona: potwierdzona dla MySQL i&nbsp;MongoDB, obalona dla PostgreSQL i&nbsp;Neo4j</h2>
  <div class="main hyp">
    <div class="hyp-l rise" style="--i:1">
      <blockquote>„Zastosowanie indeksów znacząco poprawia wydajność operacji SELECT kosztem spadku wydajności operacji INSERT i&nbsp;UPDATE”</blockquote>
      <ul class="tally">
        <li><span class="num">{count["H1-S"][0]}/{count["H1-S"][1]}</span><span>odczyty</span></li>
        <li><span class="num">{count["H1-I"][0]}/{count["H1-I"][1]}</span><span>wstawienia</span></li>
        <li><span class="num">{count["H1-U"][0]}/{count["H1-U"][1]}</span><span>aktualizacje</span></li>
      </ul>
      <p class="tally-c">komórek potwierdza H1 przy L</p>
      <p class="why"><b>Reguła</b> ustalona przed pomiarem: SZBD potwierdza H1 tylko wtedy, gdy potwierdzają ją wszystkie jego komórki.</p>
      <p class="why"><b>Przeciw H1:</b> {against}.</p>
      <ul class="keys"><li><span class="key ok"></span>potwierdza</li><li><span class="key spread"></span>≈ potwierdza w&nbsp;granicach rozrzutu</li><li><span class="key fail"></span>nie potwierdza</li><li>— Neo4j nie wykonuje scenariuszy JSON</li></ul>
    </div>
    <div class="hyp-r rise" style="--i:2">
      <table class="h1t"><thead><tr><th>L</th>{head}</tr></thead><tbody>
{chr(10).join(rows)}
      </tbody></table>
    </div>
  </div>
  <div class="note"><p>Hipoteza z regulaminu, H1 o indeksach. Reguła ustalona przed pomiarem: komórka potwierdza H1, gdy przy L odczyt w IDX jest szybszy i jego plan używa dodanego indeksu, a zapis w IDX jest wolniejszy; SZBD potwierdza H1 tylko wtedy, gdy potwierdzają ją wszystkie jego komórki. Reguła nie ma progu liczbowego, a werdykty wylicza aplikacja testowa w h1.json. Kreska w kolumnie Neo4j: scenariusze JSON go nie dotyczą. Odczyty potwierdzają w 21 z 22 komórek, aktualizacje w 8 z 8, wstawienia w 16 z 19. Werdykt ogólny: obalona, bo obalają ją PostgreSQL przez R5 i C4 oraz Neo4j przez C3 i C6. Gdzie jest inaczej: R5 to plan zapytania, pozostałe trzy to różnice poniżej 5%, w granicach rozrzutu. Czas: ok. 60 s.</p></div>
</section>
'''
    (SRC / "31-s22.part").write_text(html)


def bars_slide():
    m = means()
    scen = [
        ("R1", "szczegóły zamówienia", "<b>Bez przewagi dokumentu:</b> automat leży w&nbsp;osobnej kolekcji"),
        ("D2", "usunięcie zamówień z zależnymi", "<b>Dokument zastępuje wiersze 6 tabel,</b> a&nbsp;MongoDB i&nbsp;tak nie wygrywa"),
        ("R8", "zasięg po połączeniach przesyłek", "<b>MongoDB czyta gotowe połączenia</b> <code>shipLinks</code>; Neo4j też je ma, ale jest wolniejszy"),
    ]
    model = {"pg": "relacyjny", "mysql": "relacyjny", "mongo": "dokumentowy", "neo4j": "grafowy"}
    groups = []
    for s, label, why in scen:
        vals = {e: m[(s, e, "idx", "L")]["mean"] for e in ENGINES}
        top = max(vals.values())
        best = min(vals, key=vals.get)
        bars = "".join(
            f'<div class="bar c-{e}{" best" if e == best else ""}"><span class="bl"><i class="mk {e}"></i>{NAME[e]} <em>{model[e]}</em></span>'
            f'<span class="bt"><i style="width:{vals[e] / top * 100:.1f}%"></i></span><span class="bv">{sig3(vals[e])}</span></div>'
            for e in ENGINES
        )
        groups.append(f'<div class="mrow"><div class="bgrp"><p class="bh"><b>{s}</b> {label}</p>{bars}</div><p class="mwhy">{why}</p></div>')
    html = f'''<section class="slide" id="s-model" data-title="Model danych a wynik" data-section="4.0 · dwa modele danych">
  <div class="req"><span>4.0 · p. 1</span><span>uwaga prowadzącego · lepiej czy gorzej</span></div>
  <h2 class="rise" style="--i:0">Model dokumentowy wygrywa, gdy zmniejsza ilość pracy: w&nbsp;R8 czyta gotowe połączenia</h2>
  <div class="main mdl">
    {"".join(groups)}
  </div>
  <p class="cap rise" style="--i:3">Średni czas z&nbsp;3 przebiegów [ms], rozmiar L, IDX; skala liniowa, osobna dla każdego scenariusza. Każdy model działa w&nbsp;innym SZBD, więc różnica może wynikać także z&nbsp;silnika.</p>
  <div class="note"><p>Na 4.0 regulamin wymaga drugiego modelu danych i odpowiedzi, czy jest lepiej, czy gorzej. Trzy scenariusze, w których najwyraźniej działa model. W R1 automat leży w osobnej kolekcji, w D2 dokument zamówienia zastępuje wiersze sześciu tabel, które składają się na zamówienie, a MongoDB i tak przegrywa z PostgreSQL. W R8 MongoDB potrzebuje 201 ms wobec 886 ms w PostgreSQL, bo czyta gotowe połączenia shipLinks; Neo4j też je ma, ale potrzebuje 934 ms. Wniosek: model decyduje tam, gdzie zmienia ilość pracy. MongoDB zyskuje, gdy jedna operacja zmienia dokument z danymi osadzonymi, D5, U3, U4, albo czyta gotowe połączenia, R8. Traci przy dopisywaniu i usuwaniu pojedynczych wpisów osadzonych, C2 i D3. Czas: ok. 45 s.</p></div>
</section>
'''
    (SRC / "26-s17.part").write_text(html)


if __name__ == "__main__":
    fonts()
    h1_slide()
    bars_slide()
