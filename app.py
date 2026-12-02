# -*- coding: utf-8 -*-
"""Interfaz Streamlit — Perfil idiolectal (PLN, UMSA).
Lee los archivos que genera el notebook en la carpeta `salida/`:
  salida/1_corpus, salida/2_corpus_procesado, salida/3_resultados_tablas, salida/4_graficos
Ejecutar:  streamlit run app.py
"""
import os, glob, zipfile, tempfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import streamlit as st

plt.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "savefig.transparent": False,
    "text.color": "#1f2329", "axes.labelcolor": "#1f2329", "axes.edgecolor": "#9aa0aa",
    "axes.titlecolor": "#1f2329", "xtick.color": "#1f2329", "ytick.color": "#1f2329",
    "legend.labelcolor": "#1f2329", "grid.color": "#d5d9e1",
})

st.set_page_config(page_title="Perfil idiolectal · PLN", layout="wide")
AZUL, ORO, GRIS = "#1f3a8a", "#d68a2b", "#4b5260"
COL1, COL2 = AZUL, ORO

# ------------------------------------------------------------------ ESTILO
st.markdown("""
<style>
.stApp { background:#e4e6ea; }
[data-testid="stHeader"] { background:transparent; height:0; }
.block-container { max-width:1240px; padding:0 1.2rem 2rem 1.2rem; margin-top:0; }
[data-testid="stSidebar"] { background:#1b3a2f; }
[data-testid="stSidebar"] * { color:#e3ece7 !important; }
.banner { background:#1b3a2f; color:#fff; padding:1.6rem 2rem 3.4rem 2rem; margin:0 -1.2rem; border-bottom:4px solid #6b5fc7; }
.banner h1 { color:#fff !important; font-size:2.05rem; margin:0; padding:0; font-weight:700; letter-spacing:.2px; }
.banner p  { color:#c4d6cc; margin:.55rem 0 0 0; font-size:1rem; max-width:760px; line-height:1.45; }
.kpis { display:grid; grid-template-columns:repeat(5,1fr); gap:.9rem; margin:-2.2rem 0 1.1rem 0; position:relative; }
.kpi { background:#fff; border-top:4px solid #3b9c87; border-radius:6px; padding:.8rem 1rem; box-shadow:0 1px 3px rgba(20,33,79,.18); }
.kpi b { display:block; font-size:1.55rem; color:#1b1f2a; line-height:1.15; }
.kpi span { color:#5b6372; font-size:.84rem; }
h2, h3, h4 { color:#1b1f2a !important; }
h3 { font-size:1.15rem !important; font-weight:700; margin:1.3rem 0 .5rem 0 !important; padding:0 0 .35rem 0; border-bottom:1px solid #d5d9e1; }
.st-key-fase { border-bottom:1px solid #c9ced8; margin-bottom:1rem; }
.st-key-fase div[role="radiogroup"] { gap:.2rem; flex-wrap:wrap; }
.st-key-fase label { background:transparent; border:0; padding:.7rem 1rem .6rem 1rem; margin:0; border-radius:0; }
.st-key-fase label p { font-weight:600; font-size:.95rem; margin:0; color:#5b6372; }
.st-key-fase label:has(input:checked) { box-shadow:inset 0 -3px 0 #3b9c87; }
.st-key-fase label:has(input:checked) p { color:#2d2a6e; }
[class*="st-key-sub"] div[role="radiogroup"] { gap:.4rem; flex-wrap:wrap; }
[class*="st-key-sub"] label { background:#eceef2; border:1px solid #cfd4dc; padding:.25rem .8rem; border-radius:4px; margin:0; }
[class*="st-key-sub"] label p { font-size:.88rem; margin:0; color:#2b3140; }
[class*="st-key-sub"] label:has(input:checked) { background:#2d2a6e; border-color:#2d2a6e; }
[class*="st-key-sub"] label:has(input:checked) p { color:#fff !important; }
.st-key-fase label > div:first-child, [class*="st-key-sub"] label > div:first-child { display:none; }
.st-key-panel { background:#fff; border:1px solid #d5d9e1; border-radius:8px; padding:1.2rem 1.5rem 1.4rem 1.5rem; box-shadow:0 1px 2px rgba(20,33,79,.08); }
[data-testid="stTable"] table { width:100%; border-collapse:collapse; font-size:.86rem; }
[data-testid="stTable"] thead th { background:#14214f; color:#fff; padding:.4rem .6rem; border:1px solid #14214f; text-align:left; }
[data-testid="stTable"] tbody td, [data-testid="stTable"] tbody th { padding:.3rem .6rem; border:1px solid #dde1e8; color:#1f2937; }
[data-testid="stTable"] tbody tr:nth-child(even) { background:#f1f3f7; }
.interp { background:#f1f3f9; border-left:4px solid #2d2a6e; padding:.6rem .9rem; margin:.5rem 0 1.3rem 0;
          color:#1f2740; font-size:.92rem; border-radius:0 4px 4px 0; }
[data-testid="stMetric"] { background:#fff; border:1px solid #d5d9e1; border-top:4px solid #3b9c87; padding:.6rem .8rem; border-radius:6px; }
.tag1 { color:#1f3a8a; font-weight:700; } .tag2 { color:#b06d14; font-weight:700; }
</style>
""", unsafe_allow_html=True)
# ------------------------------------------------------------------ DATOS
def ubicar_base():
    with st.sidebar:
        st.markdown("### Origen de datos")
        subido = st.file_uploader("ZIP con la carpeta de resultados", type="zip")
        ruta = st.text_input("o carpeta local", value="salida")
    if subido is not None:
        destino = os.path.join(tempfile.gettempdir(), "idiolecto_" + str(abs(hash(subido.name + str(subido.size)))))
        if not os.path.isdir(destino):
            os.makedirs(destino, exist_ok=True)
            with zipfile.ZipFile(subido) as z:
                z.extractall(destino)
        ruta = destino
    for raiz, dirs, _ in os.walk(ruta):
        if "3_resultados_tablas" in dirs:
            return raiz
    return None

BASE = ubicar_base()
st.markdown("""<div class="banner"><h1>Perfil idiolectal de un adulto mayor — Análisis longitudinal T1 y T2</h1>
<p>Procesamiento del Lenguaje Natural · Informática · UMSA · Participante P01_M64_LP</p></div>""", unsafe_allow_html=True)
if BASE is None:
    st.error("No se encontró la carpeta de resultados. Coloca `app.py` junto a la carpeta `salida/` "
             "(la que genera el notebook) o sube el ZIP desde la barra lateral.")
    st.stop()
DIR_C, DIR_P, DIR_T = (os.path.join(BASE, d) for d in ("1_corpus", "2_corpus_procesado", "3_resultados_tablas"))

@st.cache_data(show_spinner=False)
def _leer(ruta, mtime):
    return pd.read_csv(ruta, encoding="utf-8-sig")

def T(nombre, aviso=True):
    p = os.path.join(DIR_T, nombre + ".csv")
    if os.path.exists(p):
        return _leer(p, os.path.getmtime(p))
    if aviso:
        st.warning(f"No se encontró la tabla {nombre}.csv")
    return pd.DataFrame()

def leer_csv_glob(patron):
    r = glob.glob(os.path.join(DIR_P, patron))
    return _leer(r[0], os.path.getmtime(r[0])) if r else pd.DataFrame()

def leer_txt_glob(patron):
    r = glob.glob(os.path.join(DIR_C, patron))
    return open(r[0], encoding="utf-8").read() if r else ""

# ------------------------------------------------------------------ COMPONENTES
def interp(txt):
    st.markdown(f"<div class='interp'><b>Interpretación.</b> {txt}</div>", unsafe_allow_html=True)

def sub(txt):
    st.markdown(f"### {txt}")

def tabla_top(df):
    d = df.copy().reset_index(drop=True)
    d.index = np.arange(1, len(d) + 1)
    st.table(d.round(3))

def tabla_df(df, alto=None):
    kw = {"hide_index": True}
    if alto:
        kw["height"] = alto
    d = df.round(3)
    try:
        st.dataframe(d, width="stretch", **kw)
    except Exception:
        st.dataframe(d, use_container_width=True, **kw)

def nuevo_fig(w=9, h=4.8):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=9, colors="#1f2329")
    return fig, ax

def mostrar(fig):
    try:
        st.pyplot(fig, transparent=False, facecolor="white")
    except TypeError:
        st.pyplot(fig)
    plt.close(fig)

def _tit(ax, t):
    ax.set_title(t, loc="left", fontsize=11, fontweight="bold", color="#1b3a2f")
def grafico_pares(etiquetas, v1, v2, titulo, unidad="", horizontal=True, w=9, h=None):
    etiquetas = [str(e) for e in etiquetas]
    n = len(etiquetas)
    if h is None:
        h = max(3.4, 0.34 * n + 1.3) if horizontal else 4.8
    fig, ax = nuevo_fig(w, h)
    x = np.arange(n); bw = 0.4
    if horizontal:
        ax.barh(x - bw / 2, v1, bw, color=COL1, label="T1")
        ax.barh(x + bw / 2, v2, bw, color=COL2, label="T2")
        ax.set_yticks(x); ax.set_yticklabels(etiquetas); ax.invert_yaxis(); ax.set_xlabel(unidad)
        ax.grid(axis="x", alpha=.25)
    else:
        ax.bar(x - bw / 2, v1, bw, color=COL1, label="T1")
        ax.bar(x + bw / 2, v2, bw, color=COL2, label="T2")
        ax.set_xticks(x); ax.set_xticklabels(etiquetas, rotation=40, ha="right"); ax.set_ylabel(unidad)
        ax.grid(axis="y", alpha=.25)
    _tit(ax, titulo); ax.legend(frameon=False)
    mostrar(fig)

def grafico_simple(etiquetas, valores, titulo, color=COL1, unidad="", w=7, colores=None):
    etiquetas = [str(e) for e in etiquetas]
    fig, ax = nuevo_fig(w, max(3.2, 0.32 * len(etiquetas) + 1.2))
    ax.barh(np.arange(len(etiquetas)), valores, color=colores if colores is not None else color)
    ax.set_yticks(np.arange(len(etiquetas))); ax.set_yticklabels(etiquetas); ax.invert_yaxis()
    ax.set_xlabel(unidad); ax.grid(axis="x", alpha=.25); _tit(ax, titulo)
    mostrar(fig)

def par_df(df, etiq, c1, c2, titulo, unidad="", horizontal=True, w=9):
    if df.empty:
        return
    grafico_pares(df[etiq], df[c1], df[c2], titulo, unidad, horizontal, w)

def fila(df, patron, col="indicador"):
    if df.empty or col not in df.columns:
        return None
    m = df[df[col].astype(str).str.contains(patron, case=False, regex=True)]
    return None if m.empty else m.iloc[0]

def dos_col(izq, der):
    c1, c2 = st.columns(2)
    with c1:
        izq()
    with c2:
        der()

def bloque_top(n1, n2, col, unidad="% del corpus", ocultar_func=False, nota_cmp=True):
    """Top 20 de T1 y de T2 lado a lado, y abajo gráficos comparativos."""
    o1, o2 = T(n1), T(n2)
    if o1.empty or o2.empty:
        return
    d1, d2 = o1, o2
    if ocultar_func and "solo_funcional" in o1.columns:
        d1, d2 = o1[~o1["solo_funcional"]], o2[~o2["solo_funcional"]]
    cols = [col, "frec_abs", "frec_rel_%"]
    a, b = d1.head(20), d2.head(20)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<span class='tag1'>T1 · mes 0</span>", unsafe_allow_html=True); tabla_top(a[cols])
    with c2:
        st.markdown("<span class='tag2'>T2 · mes 2</span>", unsafe_allow_html=True); tabla_top(b[cols])
    r1, r2 = dict(zip(o1[col], o1["frec_rel_%"])), dict(zip(o2[col], o2["frec_rel_%"]))
    g1, g2 = st.columns(2)
    with g1:
        grafico_pares(a[col], [r1.get(x, 0) for x in a[col]], [r2.get(x, 0) for x in a[col]],
                      "Los 20 más frecuentes de T1 y su peso en T2", unidad=unidad, w=6.5)
    with g2:
        grafico_pares(b[col], [r1.get(x, 0) for x in b[col]], [r2.get(x, 0) for x in b[col]],
                      "Los 20 más frecuentes de T2 y su peso en T1", unidad=unidad, w=6.5)
    s1, s2 = list(a[col]), list(b[col])
    comunes = [x for x in s1 if x in set(s2)]
    solo1 = [x for x in s1 if x not in set(s2)]
    solo2 = [x for x in s2 if x not in set(s1)]
    interp(f"De los 20 elementos más frecuentes de cada entrevista, <b>{len(comunes)}</b> coinciden: "
           f"{', '.join(map(str, comunes[:12])) or '—'}. "
           f"Entran solo al top 20 de T1: {', '.join(map(str, solo1[:8])) or '—'}. "
           f"Entran solo al top 20 de T2: {', '.join(map(str, solo2[:8])) or '—'}.")

def submenu(clave, opciones):
    return st.radio("Contenido", opciones, horizontal=True, key="sub_" + clave, label_visibility="collapsed")

# ================================================================== FASE 1
def fase1():
    op = submenu("f1", ["Resumen del corpus", "Lista de control", "Transcripciones"])
    if op == "Resumen del corpus":
        d = T("F2_resumen_corpus")
        if d.empty:
            return
        sub("Resumen de los dos corpus")
        res = d.set_index("corpus").T.reset_index().rename(columns={"index": "indicador"})
        tabla_df(res)
        g1 = res[res.indicador.isin(["tokens_con_muletillas", "palabras_sin_muletillas", "palabras_sin_funcionales", "tipos"])]
        g2 = res[res.indicador.isin(["muletillas", "fragmentos_autocorreccion", "etiquetas_pausa_etc", "oraciones", "turnos_HAB"])]
        dos_col(lambda: par_df(g1, "indicador", "T1", "T2", "Tamaño del corpus (HAB)", "conteo", w=6.5),
                lambda: par_df(g2, "indicador", "T1", "T2", "Turnos, oraciones, muletillas y fragmentos", "conteo", w=6.5))
        a, b = res.set_index("indicador").loc["palabras_sin_muletillas"], res.set_index("indicador").loc["tipos"]
        interp(f"T1 tiene {int(a['T1'])} palabras y T2 {int(a['T2'])} (razón {a['T2']/a['T1']:.2f}); por eso las comparaciones "
               f"posteriores usan frecuencias relativas. Tipos distintos: {int(b['T1'])} y {int(b['T2'])}.")
    elif op == "Lista de control":
        d = T("F1_checklist_normalizacion")
        if d.empty:
            return
        sub("Verificación de las normas de transcripción")
        d2 = d.copy()
        for c in d2.columns[1:]:
            d2[c] = d2[c].map(lambda x: "✔" if str(x) == "True" else "✘")
        st.table(d2.set_index(d2.columns[0]))
        interp("Cada columna corresponde a una regla del protocolo de transcripción; ✔ indica que el archivo la cumple.")
    else:
        sub("Transcripciones del participante")
        ver = st.selectbox("Versión", ["Original", "Normalizada", "Solo intervenciones del participante (normalizada)"])
        suf = {"Original": "original", "Normalizada": "normalizado", "Solo intervenciones del participante (normalizada)": "HAB_normalizado"}[ver]
        c1, c2 = st.columns(2)
        for col, tag, m in [(c1, "T1 · mes 0", "M0"), (c2, "T2 · mes 2", "M4")]:
            with col:
                st.markdown(f"**{tag}**")
                st.text_area(tag, leer_txt_glob(f"*_{m}_{suf}.txt"), height=480, label_visibility="collapsed")

# ================================================================== FASE 2
def fase2():
    op = submenu("f2", ["Tokens, lemas y POS", "Oraciones", "Palabras funcionales"])
    if op == "Tokens, lemas y POS":
        sub("Corpus tokenizado, lematizado y etiquetado")
        c = st.radio("Corpus", ["T1", "T2"], horizontal=True, key="sub_f2_c")
        d = leer_csv_glob("*_M0_tokens_lemas_pos.csv" if c == "T1" else "*_M4_tokens_lemas_pos.csv")
        if d.empty:
            st.warning("No se encontró el archivo de tokens."); return
        if "tipo" in d.columns and st.checkbox("Mostrar solo palabras (sin muletillas, fragmentos ni etiquetas)", True):
            d = d[d["tipo"] == "palabra"]
        if "pos" in d.columns:
            sel = st.multiselect("Filtrar por categoría gramatical", sorted(d["pos"].dropna().unique()))
            if sel:
                d = d[d["pos"].isin(sel)]
        st.caption(f"{len(d)} filas")
        tabla_df(d, 430)
        if "pos" in d.columns:
            v = d["pos"].value_counts().head(12)
            grafico_simple(v.index, v.values, f"Categorías gramaticales en {c} (filas mostradas)", COL1 if c == "T1" else COL2, "conteo")
    elif op == "Oraciones":
        sub("Segmentación en oraciones")
        c = st.radio("Corpus", ["T1", "T2"], horizontal=True, key="sub_f2_o")
        d = leer_csv_glob("*_M0_oraciones.csv" if c == "T1" else "*_M4_oraciones.csv")
        if d.empty:
            st.warning("No se encontró el archivo de oraciones."); return
        tabla_df(d, 430)
        d1, d2 = leer_csv_glob("*_M0_oraciones.csv"), leer_csv_glob("*_M4_oraciones.csv")
        interp(f"T1 tiene {len(d1)} oraciones y T2 {len(d2)}. La segmentación depende de la puntuación de la transcripción.")
    else:
        sub("Palabras funcionales (más frecuentes)")
        bloque_top("L_palabras_funcionales_T1", "L_palabras_funcionales_T2", "palabra")

# ================================================================== FASE 3
def lexica():
    sub("Diversidad léxica")
    d = T("L_diversidad_lexica")
    if not d.empty:
        dos_col(lambda: tabla_df(d),
                lambda: par_df(d[d.indicador.str.contains("TTR|MATTR|Herdan", regex=True)], "indicador", "T1", "T2",
                               "TTR, TTR igualado, MATTR y Herdan", "valor", w=6.5))
        t, ti, m = fila(d, r"^TTR$"), fila(d, r"^TTR igualado"), fila(d, r"^MATTR")
        if t is not None and ti is not None and m is not None:
            interp(f"El TTR simple pasa de {t['T1']:.3f} a {t['T2']:.3f}; como T2 es más largo, la comparación más justa es el TTR con la "
                   f"misma longitud ({ti['T1']:.3f} y {ti['T2']:.3f}) y el MATTR ({m['T1']:.3f} y {m['T2']:.3f}).")
    sub("Los 20 unigramas más frecuentes (con palabras funcionales)")
    bloque_top("L_unigramas_con_funcionales_T1", "L_unigramas_con_funcionales_T2", "palabra")
    sub("Los 20 unigramas más frecuentes (sin palabras funcionales)")
    bloque_top("L_unigramas_sin_funcionales_T1", "L_unigramas_sin_funcionales_T2", "palabra")
    sub("Palabras con mayor TF-IDF por turno")
    a, b = T("L_TFIDF_distintivos_T1"), T("L_TFIDF_distintivos_T2")
    if not a.empty and not b.empty:
        cols = ["palabra", "tfidf_medio_por_turno", "frec_abs"]
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<span class='tag1'>T1 · mes 0</span>", unsafe_allow_html=True); tabla_top(a.head(20)[cols])
            grafico_simple(a.head(20).palabra, a.head(20).tfidf_medio_por_turno, "TF-IDF medio por turno · T1", COL1, w=6.5)
        with c2:
            st.markdown("<span class='tag2'>T2 · mes 2</span>", unsafe_allow_html=True); tabla_top(b.head(20)[cols])
            grafico_simple(b.head(20).palabra, b.head(20).tfidf_medio_por_turno, "TF-IDF medio por turno · T2", COL2, w=6.5)
        interp(f"Palabras de contenido con mayor peso en T1: {', '.join(a.head(8).palabra)}. En T2: {', '.join(b.head(8).palabra)}. "
               "Cada turno del participante se trató como un documento.")
    sub("Palabras que cambian entre T1 y T2 (log-likelihood G2)")
    g = T("L_cambio_palabras_T1_vs_T2_G2")
    if not g.empty:
        s = g[g["significativo_p<0.05"]].head(20).copy()
        dos_col(lambda: tabla_top(s[["palabra", "frec_T1", "frec_T2", "por_mil_T1", "por_mil_T2", "G2", "mayor_en"]]),
                lambda: grafico_simple(s.palabra, s.por_mil_T2 - s.por_mil_T1, "Diferencia por mil palabras (T2 − T1)",
                                       unidad="← más en T1   ·   más en T2 →", w=6.5,
                                       colores=[COL2 if v > 0 else COL1 for v in (s.por_mil_T2 - s.por_mil_T1)]))
        m1 = list(s[s.mayor_en == "T1"].palabra[:6]); m2 = list(s[s.mayor_en == "T2"].palabra[:6])
        interp(f"Con p < 0,05, aumentan en T1: {', '.join(m1)}; aumentan en T2: {', '.join(m2)}. "
               "Estos cambios acompañan los temas de las preguntas de cada entrevista.")

def morfologica():
    sub("Categorías gramaticales")
    d = T("M_categorias_gramaticales")
    if not d.empty:
        d = d[d.pos != "OTROS"]
        dos_col(lambda: tabla_df(d), lambda: par_df(d.head(12), "pos", "T1_%", "T2_%", "% de palabras por categoría", "%", False, 6.5))
        s = d.sort_values("T1_%", ascending=False).iloc[0]
        interp(f"En ambas entrevistas la categoría más frecuente es {s['pos']} ({s['T1_%']:.1f}% en T1, {s['T2_%']:.1f}% en T2). "
               "La distribución general de categorías es similar entre tomas.")
    sub("Tiempos verbales")
    tv = T("M_tiempos_verbales")
    if not tv.empty:
        dos_col(lambda: tabla_df(tv), lambda: par_df(tv[tv.indicador.str.contains(r"\(%\)")], "indicador", "T1", "T2", "% de verbos conjugados", "%", False, 6.5))
        p, pr = fila(tv, r"^pasado \(%\)"), fila(tv, r"^presente \(%\)")
        if p is not None and pr is not None:
            interp(f"El pasado pasa de {p['T1']:.1f}% a {p['T2']:.1f}% y el presente de {pr['T1']:.1f}% a {pr['T2']:.1f}%. "
                   "T1 preguntó por infancia y juventud y T2 por trabajo actual y opinión: el cambio sigue en parte el tema.")
    sub("Modos verbales y formas no conjugadas")
    mo, nf = T("M_modos_verbales"), T("M_formas_no_conjugadas")
    dos_col(lambda: (par_df(mo, "indicador", "T1", "T2", "Modo verbal (%)", "%", False, 6.5), tabla_df(mo)),
            lambda: (par_df(nf, "forma_no_conjugada", "T1", "T2", "Formas no conjugadas", "conteo", False, 6.5), tabla_df(nf)))
    interp("Indicativo domina en ambas tomas; las categorías con muy pocos casos (imperativo, condicional) no son concluyentes.")
    sub("Pronombres personales explícitos")
    pr = T("M_pronombres_personales_explicitos")
    if not pr.empty:
        pr = pr[(pr.T1_abs + pr.T2_abs) > 0]
        dos_col(lambda: tabla_df(pr), lambda: par_df(pr, "pronombre", "T1_por_mil", "T2_por_mil", "Pronombres por mil palabras", "por mil", False, 6.5))
        y, n = fila(pr, r"^yo$", "pronombre"), fila(pr, r"^nosotros$", "pronombre")
        if y is not None and n is not None:
            interp(f"«yo» pasa de {y['T1_por_mil']:.1f} a {y['T2_por_mil']:.1f} por mil y «nosotros» de {n['T1_por_mil']:.1f} a {n['T2_por_mil']:.1f}. "
                   "El participante se expresa sobre todo en primera persona del plural.")
    sub("Formas verbales recurrentes")
    a, b = T("M_formas_verbales_recurrentes_T1"), T("M_formas_verbales_recurrentes_T2")
    if not a.empty and not b.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<span class='tag1'>T1 · mes 0</span>", unsafe_allow_html=True); tabla_top(a.head(20))
        with c2:
            st.markdown("<span class='tag2'>T2 · mes 2</span>", unsafe_allow_html=True); tabla_top(b.head(20))
        interp("Se listan las 20 formas verbales conjugadas más repetidas de cada entrevista, con su lema y tiempo.")

def sintactica():
    sub("Indicadores sintácticos")
    d = T("S_indicadores_sintacticos")
    if not d.empty:
        pct = d[d.indicador.str.contains(r"\(%\)")]
        lon = d[d.indicador.str.contains(r"longitud media|longitud mediana|palabras por verbo", regex=True)]
        tabla_df(d)
        dos_col(lambda: par_df(pct, "indicador", "T1", "T2", "Oraciones simples, compuestas y subordinadas (%)", "%", True, 6.5),
                lambda: par_df(lon, "indicador", "T1", "T2", "Longitud de oración y palabras por verbo", "palabras", True, 6.5))
        a, b, c = fila(d, r"^oraciones \(n\)"), fila(d, r"^longitud media"), fila(d, r"palabras por verbo")
        if a is not None and b is not None and c is not None:
            interp(f"Oraciones: {int(a['T1'])} en T1 y {int(a['T2'])} en T2; longitud media {b['T1']:.1f} y {b['T2']:.1f} palabras. "
                   f"La longitud depende de la puntuación de la transcripción; las palabras por verbo conjugado ({c['T1']:.2f} y {c['T2']:.2f}) "
                   "son menos sensibles a ese factor.")
    sub("Distribución de la longitud de las oraciones")
    o1, o2 = T("S_oraciones_T1"), T("S_oraciones_T2")
    if not o1.empty and not o2.empty:
        fig, ax = nuevo_fig(9, 3.8)
        mx = int(max(o1.palabras.max(), o2.palabras.max())) + 10
        bins = np.arange(0, mx + 10, 10)
        ax.hist(o1.palabras, bins=bins, alpha=.6, color=COL1, label="T1")
        ax.hist(o2.palabras, bins=bins, alpha=.6, color=COL2, label="T2")
        ax.set_xlabel("palabras por oración"); ax.set_ylabel("oraciones"); ax.legend(frameon=False)
        _tit(ax, "Histograma de longitud de oración"); mostrar(fig)
        interp(f"Mediana: {o1.palabras.median():.0f} palabras en T1 y {o2.palabras.median():.0f} en T2; "
               f"oración más larga: {int(o1.palabras.max())} y {int(o2.palabras.max())}.")
    sub("Secuencias gramaticales de interés")
    sq = T("S_secuencias_POS_objetivo")
    if not sq.empty:
        dos_col(lambda: tabla_df(sq), lambda: par_df(sq, "secuencia", "T1_%", "T2_%", "% de bigramas POS", "%", True, 6.5))
        interp("Las secuencias determinante + sustantivo, adposición + determinante y pronombre + verbo son las más regulares; "
               "sus porcentajes cambian poco entre tomas.")
    sub("Los 20 bigramas POS más frecuentes")
    bloque_top("S_POS_bigramas_T1", "S_POS_bigramas_T2", "secuencia_POS")
    sub("Los 20 trigramas POS más frecuentes")
    bloque_top("S_POS_trigramas_T1", "S_POS_trigramas_T2", "secuencia_POS")
    sub("Relaciones de dependencia")
    dp = T("S_relaciones_dependencia")
    if not dp.empty:
        dp = dp.sort_values("T1_%", ascending=False).head(15)
        dos_col(lambda: tabla_df(dp), lambda: par_df(dp, "relacion", "T1_%", "T2_%", "% de tokens por relación", "%", True, 6.5))
        interp("Se muestran las 15 relaciones de dependencia más frecuentes en T1 y su peso en T2.")

def semantica():
    sub("Campos temáticos")
    cf = T("Se_campos_tematicos")
    if not cf.empty:
        dos_col(lambda: tabla_df(cf), lambda: par_df(cf, "campo_tematico", "T1_%", "T2_%", "% de lemas de contenido", "%", True, 6.5))
        sa = fila(cf, r"sin campo", "campo_tematico")
        eco = T("Se_eco_tematico")
        txt = ""
        if sa is not None:
            txt += f"El diccionario no asigna campo al {sa['T1_%']:.0f}% (T1) y {sa['T2_%']:.0f}% (T2) de los lemas de contenido. "
        if not eco.empty:
            txt += f"Eco temático (palabras de la respuesta que ya estaban en la pregunta): {eco.iloc[0]['T1']:.1f}% en T1 y {eco.iloc[0]['T2']:.1f}% en T2. "
        interp(txt + "Los campos que dominan cada entrevista siguen las preguntas planteadas, por lo que no se interpretan como preferencia del hablante.")
    sub("Los 20 lemas de contenido más frecuentes")
    bloque_top("Se_lemas_contenido_T1", "Se_lemas_contenido_T2", "lema")
    sub("Palabras relacionadas y agrupamiento semántico")
    a, b, k = T("Se_palabras_relacionadas_spaCy"), T("Se_palabras_relacionadas_FastText"), T("Se_agrupamiento_semantico_KMeans")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Vecinos semánticos (vectores spaCy)**"); tabla_df(a)
    with c2:
        st.markdown("**Vecinos semánticos (FastText entrenado en los corpus)**"); tabla_df(b)
    st.markdown("**Agrupamiento de intervenciones (KMeans)**"); tabla_df(k)
    interp("Con corpus de pocos miles de palabras, los vecinos de FastText son poco estables; los vectores preentrenados de spaCy dan relaciones más reconocibles.")
    sub("Similitud semántica T1 – T2 con Transformers")
    tr = T("Transformer_similitud_T1_T2")
    if not tr.empty:
        tabla_df(tr)
        fig, ax = nuevo_fig(7, 3.2)
        cols = [c for c in ["sim_media_dentro_T1", "sim_media_dentro_T2", "sim_media_entre_T1_T2"] if c in tr.columns]
        x = np.arange(len(tr)); w = 0.8 / max(len(cols), 1)
        for i, c in enumerate(cols):
            ax.bar(x + i * w, tr[c], w, label=c.replace("sim_media_", "").replace("_", " "))
        ax.set_xticks(x + w); ax.set_xticklabels(tr["modelo"]); ax.legend(frameon=False, fontsize=8); _tit(ax, "Similitud media entre oraciones (coseno)")
        mostrar(fig)
        interp("Los embeddings promedio tienden a dar similitudes altas. Lo informativo es comparar la similitud entre T1 y T2 con la similitud "
               "interna de cada entrevista.")

def pragmatica():
    sub("Recursos pragmáticos por categoría")
    d = T("P_resumen_por_categoria")
    if not d.empty:
        dos_col(lambda: tabla_df(d), lambda: par_df(d, "categoria", "T1_por_mil", "T2_por_mil", "Frecuencia por mil palabras", "por mil", True, 6.5))
        m = fila(d, r"^Marcadores", "categoria"); c = fila(d, r"confirmaci", "categoria")
        if m is not None and c is not None:
            interp(f"Los marcadores discursivos están presentes en ambas tomas ({m['T1_por_mil']:.1f} y {m['T2_por_mil']:.1f} por mil). "
                   f"El «no» de confirmación pasa de {c['T1_abs']:.0f} a {c['T2_abs']:.0f} casos. Las categorías con pocos casos no son concluyentes.")
    sub("Expresiones más frecuentes")
    e = T("P_expresiones_detalle")
    if not e.empty:
        e = e.assign(total=e.T1_abs + e.T2_abs).sort_values("total", ascending=False).head(20)
        dos_col(lambda: tabla_top(e[["categoria", "expresion", "T1_abs", "T2_abs"]]),
                lambda: par_df(e, "expresion", "T1_por_mil", "T2_por_mil", "Por mil palabras", "por mil", True, 6.5))
        interp(f"Las expresiones más repetidas son: {', '.join(e.expresion.head(8))}.")
    sub("Cómo inicia y cierra sus intervenciones (3 primeras / últimas palabras)")
    for nombre, tit in [("P_iniciar_turno_3_palabras", "Inicios de turno"), ("P_concluir_turno_3_palabras", "Cierres de turno")]:
        d = T(nombre)
        if d.empty:
            continue
        d = d.assign(total=d.T1 + d.T2).sort_values("total", ascending=False).head(15)
        st.markdown(f"**{tit}**")
        dos_col(lambda d=d: tabla_top(d[["expresion", "T1", "T2"]]), lambda d=d, tit=tit: par_df(d, "expresion", "T1", "T2", tit, "casos", True, 6.5))
    interp("Se muestran las construcciones que el participante repite al empezar y terminar sus turnos de habla.")

def estilistica():
    sub("Muletillas")
    mu = T("E_muletillas")
    if not mu.empty:
        dos_col(lambda: tabla_df(mu), lambda: par_df(mu, "muletilla", "T1_por_mil", "T2_por_mil", "Muletillas por mil palabras", "por mil", False, 6.5))
        t = fila(mu, r"^TOTAL", "muletilla")
        if t is not None:
            interp(f"Total de muletillas: {t['T1_abs']:.0f} en T1 ({t['T1_por_mil']:.1f} por mil) y {t['T2_abs']:.0f} en T2 ({t['T2_por_mil']:.1f} por mil). "
                   "«eh» y «ah» son las más usadas en ambas tomas.")
    sub("Longitud de intervenciones y de palabras")
    li = T("E_longitud_intervenciones")
    if not li.empty:
        tabla_df(li)
        g = li[li.indicador.str.contains(r"longitud media|mediana", regex=True)]
        par_df(g, "indicador", "T1", "T2", "Longitud de las intervenciones", "palabras", True, 8)
        interp("Las intervenciones son más largas en T2, lo que coincide con preguntas que piden respuestas más extensas.")
    sub("Repeticiones, autocorrecciones y pausas")
    rp = T("E_palabra_repeticiones_pausas")
    if not rp.empty:
        dos_col(lambda: tabla_df(rp), lambda: par_df(rp, "indicador", "T1", "T2", "Repeticiones, autocorrecciones y pausas", "valor", True, 6.5))
        interp("Se cuentan repeticiones consecutivas, fragmentos de palabra autocorregidos y pausas etiquetadas en la transcripción.")
    sub("Expresiones recurrentes en ambas entrevistas")
    ex = T("E_expresiones_recurrentes_en_ambos_corpus")
    if not ex.empty:
        ex = ex.head(20)
        dos_col(lambda: tabla_top(ex[["ngrama", "frec_T1", "frec_T2", "por_mil_T1", "por_mil_T2"]]),
                lambda: par_df(ex, "ngrama", "por_mil_T1", "por_mil_T2", "Por mil n-gramas", "por mil", True, 6.5))
        interp(f"Expresiones que se repiten en T1 y T2: {', '.join(ex.ngrama.head(10))}.")

def fase3():
    op = submenu("f3", ["Léxica", "Morfológica", "Sintáctica", "Semántica", "Pragmática", "Estilística"])
    {"Léxica": lexica, "Morfológica": morfologica, "Sintáctica": sintactica,
     "Semántica": semantica, "Pragmática": pragmatica, "Estilística": estilistica}[op]()

# ================================================================== FASE 4
def vista_ngramas(tipo, etiqueta):
    sub(f"Los 20 {etiqueta} más frecuentes")
    ocultar = st.checkbox("Ocultar los formados solo por palabras funcionales", key=f"of_{tipo}")
    bloque_top(f"N_{tipo}_T1", f"N_{tipo}_T2", "ngrama", ocultar_func=ocultar)

def vista_caracteristicas():
    sub("Expresiones características (presentes en T1 y T2)")
    n = st.radio("Longitud", ["Todas", "Bigramas", "Trigramas", "Tetragramas"], horizontal=True, key="sub_f4_car")
    d = T("N_expresiones_caracteristicas")
    if d.empty:
        return
    d = d[d["en_ambos"]]
    if n != "Todas":
        d = d[d["n"] == {"Bigramas": 2, "Trigramas": 3, "Tetragramas": 4}[n]]
    d = d.assign(minimo=d[["frec_T1", "frec_T2"]].min(axis=1), total=d.frec_T1 + d.frec_T2)
    d = d.sort_values(["minimo", "total"], ascending=False).head(20)
    dos_col(lambda: tabla_top(d[["ngrama", "n", "frec_T1", "frec_T2"]]),
            lambda: par_df(d, "ngrama", "frec_T1", "frec_T2", "Frecuencia absoluta", "veces", True, 6.5))
    interp(f"Combinaciones que aparecen en ambas entrevistas: {', '.join(d.ngrama.head(10))}. "
           "Son recurrentes en este participante; que sean distintivas requiere compararlas con otros entrevistados.")

def vista_comparacion():
    tipo = st.radio("Tipo de n-grama", ["unigramas", "bigramas", "trigramas"], horizontal=True, key="sub_f4_cmp_t")
    cat = st.radio("Categoría", ["En ambos corpus", "Desaparecen en T2", "Nuevos en T2", "Aumentan en T2", "Disminuyen en T2"],
                   horizontal=True, key="sub_f4_cmp_c")
    nombre = {"En ambos corpus": "en_ambos_top20", "Desaparecen en T2": "desaparecen_en_T2_top20", "Nuevos en T2": "nuevos_en_T2_top20",
              "Aumentan en T2": "aumentan_en_T2", "Disminuyen en T2": "disminuyen_en_T2"}[cat]
    d = T(f"N_{tipo}_{nombre}")
    sub(f"{cat} · {tipo}")
    if not d.empty:
        d = d.head(20)
        dos_col(lambda: tabla_top(d[["ngrama", "frec_T1", "frec_T2", "por_mil_T1", "por_mil_T2", "dif_por_mil"]]),
                lambda: par_df(d, "ngrama", "por_mil_T1", "por_mil_T2", "Frecuencia por mil n-gramas", "por mil", True, 6.5))
        interp(f"{cat}: {', '.join(d.ngrama.head(8))}.")
    sub("Solapamiento entre entrevistas")
    s = T("N_solapamiento_T1_T2")
    if not s.empty:
        c1, c2 = st.columns([1, 1])
        with c1:
            tabla_df(s)
        with c2:
            fig, ax = nuevo_fig(6.5, 3.4)
            y = np.arange(len(s))
            ax.barh(y, s.compartidos, color="#1b2a4a", label="compartidos")
            ax.barh(y, s.solo_T1, left=s.compartidos, color=COL1, label="solo T1")
            ax.barh(y, s.solo_T2, left=s.compartidos + s.solo_T1, color=COL2, label="solo T2")
            ax.set_yticks(y); ax.set_yticklabels(s.tipo); ax.invert_yaxis(); ax.legend(frameon=False, fontsize=8)
            _tit(ax, "Tipos de n-grama compartidos y exclusivos"); mostrar(fig)
        j = s.set_index("tipo")["Jaccard_pct"]
        interp("Índice de Jaccard: " + ", ".join(f"{k} {v:.1f}%" for k, v in j.items()) +
               ". El solapamiento baja al aumentar la longitud del n-grama, algo esperable en corpus pequeños.")

def fase4():
    op = submenu("f4", ["Unigramas", "Bigramas", "Trigramas", "Expresiones características", "Comparación T1 vs T2"])
    if op == "Unigramas":
        vista_ngramas("unigramas", "unigramas")
    elif op == "Bigramas":
        vista_ngramas("bigramas", "bigramas")
    elif op == "Trigramas":
        vista_ngramas("trigramas", "trigramas")
    elif op == "Expresiones características":
        vista_caracteristicas()
    else:
        vista_comparacion()

# ================================================================== FASE 5
def fase5():
    op = submenu("f5", ["Matriz de características", "Perfil por dimensión", "Rasgos distintivos"])
    m = T("5_matriz_caracteristicas_T1_T2")
    if op == "Matriz de características":
        sub("Matriz de características lingüísticas (T1 y T2)")
        if m.empty:
            return
        dims = ["Todas"] + list(m.dimension.unique())
        dsel = st.selectbox("Dimensión", dims)
        d = m if dsel == "Todas" else m[m.dimension == dsel]
        cols = [c for c in ["dimension", "indicador", "unidad", "T1", "T2", "dif_abs", "cambio_%", "concluyente"] if c in d.columns]
        tabla_df(d[cols], 480)
        if dsel != "Todas":
            g = d[d["en_vector"]] if "en_vector" in d.columns else d
            par_df(g.head(25), "indicador", "T1_norm", "T2_norm", f"Indicadores normalizados · {dsel}", "valor normalizado (0–1)", True, 9)
        interp("Cada indicador se normalizó dividiendo por el máximo entre T1 y T2 (Min-Max con mínimo en 0). "
               "«concluyente» = falso indica indicadores con muy pocos casos.")
    elif op == "Perfil por dimensión":
        sub("Vector del perfil I_p(t) = [L, M, S, Se, P, E]")
        v = T("5_vector_perfil_Ip_por_dimension")
        if v.empty:
            return
        c1, c2 = st.columns(2)
        with c1:
            tabla_df(v)
            par_df(v, "dimensión", "T1", "T2", "Valor medio normalizado por dimensión", "valor", False, 6)
        with c2:
            dims, a, b = list(v["dimensión"]), list(v["T1"]), list(v["T2"])
            ang = np.linspace(0, 2 * np.pi, len(dims), endpoint=False).tolist()
            fig = plt.figure(figsize=(5.4, 5.4)); ax = plt.subplot(111, polar=True)
            for vals, col, lab in [(a, COL1, "T1"), (b, COL2, "T2")]:
                ax.plot(ang + ang[:1], vals + vals[:1], color=col, lw=2, label=lab)
                ax.fill(ang + ang[:1], vals + vals[:1], color=col, alpha=.15)
            ax.set_xticks(ang); ax.set_xticklabels(dims); ax.set_ylim(0, 1.05); ax.legend(loc="lower right", frameon=False)
            fig.patch.set_facecolor("white"); ax.set_facecolor("white")
            ax.set_title("Perfil idiolectal T1 vs T2", color="#1b3a2f", fontweight="bold"); mostrar(fig)
        dif = (v["T2"] - v["T1"]).abs()
        mx = v.loc[dif.idxmax(), "dimensión"]
        interp(f"La dimensión con mayor diferencia entre T1 y T2 es «{mx}»; las demás son más cercanas. "
               "El valor de cada dimensión es el promedio de sus indicadores normalizados.")
    else:
        sub("Rasgos y expresiones distintivas")
        busca = [("TTR con igual longitud", r"^TTR igualado"), ("Palabras por verbo conjugado", r"palabras por verbo"),
                 ("Muletillas totales (por mil)", r"muletillas totales"), ("Longitud media de palabra", r"longitud promedio de palabra|longitud media de palabra")]
        cols = st.columns(4)
        for col, (lab, pat) in zip(cols, busca):
            r = fila(m, pat)
            if r is not None:
                col.metric(lab, f"{r['T1']:.2f} → {r['T2']:.2f}", help="T1 → T2")
        a, b = T("L_TFIDF_distintivos_T1"), T("L_TFIDF_distintivos_T2")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<span class='tag1'>Palabras características · T1</span>", unsafe_allow_html=True)
            if not a.empty: tabla_top(a.head(10)[["palabra", "tfidf_medio_por_turno", "frec_abs"]])
        with c2:
            st.markdown("<span class='tag2'>Palabras características · T2</span>", unsafe_allow_html=True)
            if not b.empty: tabla_top(b.head(10)[["palabra", "tfidf_medio_por_turno", "frec_abs"]])
        e = T("E_expresiones_recurrentes_en_ambos_corpus")
        if not e.empty:
            st.markdown("**Expresiones que se repiten en ambas entrevistas**")
            e = e.head(15)
            dos_col(lambda: tabla_top(e[["ngrama", "frec_T1", "frec_T2"]]),
                    lambda: par_df(e, "ngrama", "frec_T1", "frec_T2", "Frecuencia absoluta", "veces", True, 6.5))
        interp("Rasgos con respaldo en las dos entrevistas: diversidad léxica corregida por longitud, estructura gramatical básica, "
               "tasa de muletillas y las expresiones recurrentes listadas. Sin un corpus de otros entrevistados no se declaran exclusivas del hablante.")

# ================================================================== FASE 6
def fase6():
    op = submenu("f6", ["Estables y variables", "Cambios de vocabulario (G2)", "Similitud T1–T2", "N-gramas compartidos"])
    if op == "Estables y variables":
        es, va = T("6_caracteristicas_estables"), T("6_caracteristicas_variables")
        sub("Características estables (|cambio| dentro del umbral)")
        if not es.empty:
            tabla_df(es, 330)
        sub("Características variables")
        if not va.empty:
            c1, c2 = st.columns([1, 1])
            with c1:
                tabla_df(va, 430)
            with c2:
                g = va.reindex(va["cambio_%"].abs().sort_values(ascending=False).index).head(20)
                grafico_simple(g.indicador, g["cambio_%"], "Mayor cambio relativo T1 → T2 (%)", unidad="cambio %", w=6.5,
                               colores=[COL2 if v > 0 else COL1 for v in g["cambio_%"]])
        interp(f"Se clasificaron {len(es)} indicadores como estables y {len(va)} como variables (solo indicadores concluyentes). "
               "Los cambios más grandes coinciden con los temas de las preguntas y con indicadores de pocos casos.")
    elif op == "Cambios de vocabulario (G2)":
        sub("Palabras con cambio significativo entre T1 y T2")
        d = T("6_palabras_con_cambio_significativo_G2")
        if not d.empty:
            dif = d.por_mil_T2 - d.por_mil_T1
            dos_col(lambda: tabla_top(d[["palabra", "frec_T1", "frec_T2", "G2", "mayor_en"]]),
                    lambda: grafico_simple(d.palabra, dif, "Diferencia por mil palabras (T2 − T1)", unidad="← más en T1 · más en T2 →",
                                           w=6.5, colores=[COL2 if v > 0 else COL1 for v in dif]))
            interp(f"Más frecuentes en T1: {', '.join(d[d.mayor_en == 'T1'].palabra.head(6))}. "
                   f"Más frecuentes en T2: {', '.join(d[d.mayor_en == 'T2'].palabra.head(6))}.")
    elif op == "Similitud T1–T2":
        sub("Similitud coseno entre T1 y T2")
        s = T("6_similitud_coseno_T1_T2")
        if not s.empty:
            dos_col(lambda: tabla_df(s),
                    lambda: grafico_simple(s.representacion, s.similitud_coseno_T1_T2, "Similitud coseno", COL1, "coseno (0–1)", 7))
            lo = s.loc[s.similitud_coseno_T1_T2.idxmin()]
            interp(f"La similitud más baja es «{lo['representacion']}» ({lo['similitud_coseno_T1_T2']:.3f}). "
                   "Las similitudes de embeddings tienden a ser altas; se interpretan junto con las demás medidas.")
        tr = T("Transformer_similitud_T1_T2", False)
        if not tr.empty:
            st.markdown("**Transformers**"); tabla_df(tr)
    else:
        sub("N-gramas compartidos y estables")
        d = T("6_ngramas_compartidos_estables")
        if not d.empty:
            tabla_top(d[["ngrama", "n", "frec_T1", "frec_T2", "por_mil_T1", "por_mil_T2"]])
        s = T("N_solapamiento_T1_T2")
        if not s.empty:
            tabla_df(s)
        interp("Solo se listan los n-gramas que aparecen en ambas entrevistas con variación relativa dentro del umbral de estabilidad.")

# ------------------------------------------------------------------ NAVEGACIÓN
FASES = {"Fase 1 · Corpus": fase1, "Fase 2 · Preprocesamiento": fase2, "Fase 3 · Dimensiones": fase3,
         "Fase 4 · N-gramas": fase4, "Fase 5 · Perfil idiolectal": fase5, "Fase 6 · Estabilidad y variación": fase6}
fase = st.radio("Fase", list(FASES), horizontal=True, key="fase", label_visibility="collapsed")
st.markdown("<hr style='margin:.6rem 0 .8rem 0;border-color:#c3cad6'>", unsafe_allow_html=True)
FASES[fase]()
