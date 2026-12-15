import json
import numpy as np, pandas as pd, streamlit as st
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from core import db, ui, runtime
from core.labels import EM, ID, INK, icon

runtime.boot()
ui.setup("Evaluasi model")
st.markdown('<p class="lead">Halaman untuk peneliti. Membandingkan model pada data uji yang tidak dipakai saat pelatihan.</p>', unsafe_allow_html=True)
TEST = db.ROOT / "data" / "test_seed0.csv"

with st.container(border=True):
    a, b, c, d = st.columns([1.3, 1, 1, 1.2], vertical_alignment="center")
    a.markdown('<div class="muted">Pembagian data</div><b>80 / 10 / 10, berstrata</b>', unsafe_allow_html=True)
    b.markdown('<div class="muted">Pengulangan</div><b>5 seed (baseline), 1 seed (IndoBERT)</b>', unsafe_allow_html=True)
    c.markdown('<div class="muted">Metrik utama</div><b>F1 makro</b>', unsafe_allow_html=True)
    run = d.button("▷ Jalankan evaluasi", type="primary", use_container_width=True, help="Mengevaluasi ulang model aktif pada data uji seed 0 (sekitar 1 menit di CPU).")

E = db.evaluations()
act = E[E.is_active == 1]
if run and TEST.exists() and not act.empty:
    P = runtime.load_predictor()
    T = pd.read_csv(TEST)
    with st.spinner(f"Menjalankan model pada {len(T)} ulasan uji…"):
        pe, ps = P.predict(T.text.tolist(), bs=32)
    p = pe.argmax(1)
    db.update_evaluation(int(act.mid.iloc[0]), float(f1_score(T.y, p, average="macro")), float(accuracy_score(T.y, p)),
                         float(f1_score(T.s, ps.argmax(1), average="macro")), confusion_matrix(T.y, p, labels=range(5)).tolist(), len(T))
    st.rerun()

if E.f1_macro.isna().all():
    ui.note("info", "<b>Belum ada hasil evaluasi.</b> Tekan Jalankan evaluasi, atau latih model dengan skrip di folder training.")
else:
    ui.note("ok", "Semua angka di bawah berasal dari data uji (10% dari data, tidak dilihat model saat berlatih) dan dihitung oleh skrip di folder <code>training</code>.")

with st.container(border=True):
    st.subheader("Perbandingan model")
    rows = ""
    for _, r in E.iterrows():
        def f(v, sd=None):
            if pd.isna(v): return "—"
            return ui.num(v, 3) + (f" ± {ui.num(sd,3)}" if sd is not None and not pd.isna(sd) else "")
        tag = '<span class="tag">Usulan</span>' if r.is_proposed else ""
        seeds = f' <span class="muted">({int(r.n_seeds)} seed)</span>' if not pd.isna(r.n_seeds) else ""
        rows += (f'<tr class="{"prop" if r.is_proposed else ""}"><td><b>{r["name"]}</b>{tag}{seeds}</td><td class="n">{f(r.f1_macro, r.f1_sd)}</td>'
                 f'<td class="n">{f(r.accuracy, r.acc_sd)}</td><td class="n">{f(r.f1_sentiment)}</td></tr>')
    st.markdown(f'<table class="tb"><tr><th>Model</th><th class="n">F1 makro emosi</th><th class="n">Akurasi emosi</th><th class="n">F1 makro sentimen</th></tr>{rows}</table>', unsafe_allow_html=True)
    st.markdown('<p class="muted" style="margin-top:8px">Sentimen pada model emosi dihitung dari emosi terprediksi (Senang dan Cinta positif, sisanya negatif).</p>', unsafe_allow_html=True)

l, r_ = st.columns([1.3, 1], gap="large")
with l, st.container(border=True):
    st.subheader("Matriks konfusi")
    am = act.iloc[0] if not act.empty else None
    if am is None or pd.isna(am.cm_json):
        st.markdown('<span class="muted">Belum ada.</span>', unsafe_allow_html=True)
    else:
        cm = np.array(json.loads(am.cm_json)); rec = cm / cm.sum(1, keepdims=True)
        st.markdown(f'<span class="muted">Model aktif: {am["name"]}. Baris: label asli. Kolom: prediksi model. Warna menunjukkan recall per baris.</span>', unsafe_allow_html=True)
        h = '<div class="cm" style="grid-template-columns:90px repeat(5,1fr);margin-top:10px"><div></div>' + "".join(f'<div style="color:{INK[e]};font-weight:600">{ID[e]}</div>' for e in EM)
        for i, e in enumerate(EM):
            h += f'<div style="text-align:left;color:{INK[e]};font-weight:600">{icon(e,16)} {ID[e]}</div>'
            for j in range(5):
                a_ = rec[i, j]; bg = f"rgba(53,17,116,{0.08 + 0.8 * a_:.2f})"
                h += f'<div style="background:{bg};color:{"#fff" if a_ > .45 else "#1B1230"};font-weight:{700 if i == j else 400}">{cm[i, j]}</div>'
        st.markdown(h + "</div>", unsafe_allow_html=True)
with r_, st.container(border=True):
    st.subheader("Ablasi: satu atau dua kepala")
    st.markdown('<span class="muted">Apakah sinyal sentimen membantu menebak emosi? Seed dan data uji sama.</span>', unsafe_allow_html=True)
    one = E[E.method == "lora1"]; two = E[E.method == "lora2"]
    if one.empty or two.empty or one.f1_macro.isna().all():
        st.markdown('<span class="muted">Belum ada hasil.</span>', unsafe_allow_html=True)
    else:
        v1, v2 = float(one.f1_macro.iloc[0]), float(two.f1_macro.iloc[0])
        t1, t2 = st.columns(2)
        t1.markdown(ui.kpi("Hanya emosi", ui.num(v1, 3), "F1 makro emosi"), unsafe_allow_html=True)
        t2.markdown(ui.kpi("Emosi + sentimen", ui.num(v2, 3), "F1 makro emosi"), unsafe_allow_html=True)
        dlt = v2 - v1
        st.markdown(ui.kpi("Selisih", ("+" if dlt >= 0 else "") + ui.num(dlt, 3), "dua kepala dikurangi satu kepala. Satu seed, jadi selisih kecil belum tentu nyata."), unsafe_allow_html=True)
