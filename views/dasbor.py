import pandas as pd, streamlit as st
from core import db, ui, runtime
from core.labels import EM, ID, NEGATIF, BAR, INK, icon

runtime.boot()
ui.setup("Dasbor produk")
st.markdown('<p class="lead">Ringkasan emosi seluruh ulasan satu produk, dan daftar ulasan yang perlu dibalas penjual.</p>', unsafe_allow_html=True)
S = st.session_state
S.setdefault("open_pid", None)

prods = db.products()
f1, f2, _ = st.columns([1.3, 1, 2])
names = ["Semua produk"] + prods["name"].tolist()
sel = f1.selectbox("Produk", names)
per = f2.selectbox("Periode", ["Semua waktu", "30 hari terakhir", "7 hari terakhir"])
pid_filter = None if sel == names[0] else int(prods.loc[prods.name == sel, "id"].iloc[0])
days = {"Semua waktu": None, "30 hari terakhir": 30, "7 hari terakhir": 7}[per]
D = db.preds_for(pid_filter, days)

if D.empty:
    ui.note("info", "Belum ada ulasan yang dianalisis. Unggah CSV atau simpan hasil dari halaman Analisis ulasan. "
            "Untuk mencoba dasbor, muat 40 ulasan contoh di bawah.")
    demo = db.ROOT / "data" / "demo_ulasan.csv"
    if demo.exists() and st.button("Muat 40 ulasan contoh", type="primary"):
        P = runtime.load_predictor()
        dd = pd.read_csv(demo)
        pe, ps = P.predict(dd["review_text"].tolist())
        bar = st.progress(0.0, text="Menyimpan dan mencari kata pemicu…")
        for i, row in dd.iterrows():
            k = int(pe[i].argmax()); ex = P.explain(row["review_text"], k) if EM[k] in NEGATIF else []
            db.save_review(row["review_text"], db.get_or_create_product(str(row["product_id"])), "csv", pe[i], ps[i], ex)
            bar.progress((i + 1) / len(dd))
        st.rerun()
    st.stop()

n = len(D); cnt = D.emotion.value_counts()
dom = cnt.index[0]; neg = int(D.emotion.isin(NEGATIF).sum())
todo = D[D.emotion.isin(NEGATIF) & (D.replied == 0)]
k1, k2, k3, k4 = st.columns(4)
k1.markdown(ui.kpi("Total ulasan", f"{n}", "Sudah dianalisis semua"), unsafe_allow_html=True)
k2.markdown(ui.kpi("Emosi dominan", f'<span style="color:{INK[dom]}">{icon(dom,28)} {ID[dom]}</span>', f"{ui.pct(cnt[dom]/n,1)} dari seluruh ulasan"), unsafe_allow_html=True)
k3.markdown(ui.kpi("Emosi negatif", f'<span style="color:{INK["Anger"]}">{neg}</span>', f"{ui.pct(neg/n,1)} dari total: Marah, Sedih, Takut"), unsafe_allow_html=True)
k4.markdown(ui.kpi("Perlu dibalas", f"{len(todo)}", "Ulasan negatif yang belum ditanggapi"), unsafe_allow_html=True)
st.write("")

c1, c2 = st.columns(2, gap="large")
with c1, st.container(border=True):
    st.subheader("Sebaran emosi")
    rows = ""
    for e in sorted(EM, key=lambda x: -cnt.get(x, 0)):
        v = int(cnt.get(e, 0))
        rows += (f'<div class="lab" style="color:{INK[e]}">{icon(e,18)} {ID[e]}</div><div class="trk"><div class="fil" style="width:{v/n*100:.1f}%;background:{BAR[e]}"></div></div>'
                 f'<div class="val" style="font-family:Fira Code,monospace;font-size:.88rem">{v} · {ui.pct(v/n,1)}</div>')
    st.markdown(f'<div class="bars" style="grid-template-columns:92px 1fr 110px">{rows}</div>', unsafe_allow_html=True)
with c2, st.container(border=True):
    st.subheader("Kata pemicu emosi negatif")
    tw = db.trigger_words(D[D.emotion.isin(NEGATIF)].pid.tolist()).head(5)
    if tw.empty:
        st.markdown('<span class="muted">Belum ada. Kata pemicu muncul setelah ulasan dianalisis satu per satu atau lewat tombol Buka di antrean.</span>', unsafe_allow_html=True)
    else:
        mx = tw.n.max(); rows = ""
        for _, r in tw.iterrows():
            rows += (f'<div class="lab">{r.word}</div><div class="trk"><div class="fil" style="width:{r.n/mx*100:.0f}%;background:#351174"></div></div><div class="val">{r.n}</div>')
        st.markdown(f'<div class="bars" style="grid-template-columns:110px 1fr 36px">{rows}</div><p class="muted" style="margin-top:10px">Jumlah ulasan negatif yang memuat kata tersebut.</p>', unsafe_allow_html=True)

st.write("")
with st.container(border=True):
    h1, h2 = st.columns([1.4, 2])
    h1.subheader("Ulasan yang perlu dibalas")
    opts = [f"Semua {len(todo)}"] + [f"{ID[e]} {int((todo.emotion==e).sum())}" for e in ("Anger", "Sadness", "Fear")]
    ch = h2.radio("Filter emosi", opts, horizontal=True, label_visibility="collapsed")
    view = todo if ch == opts[0] else todo[todo.emotion == {ID[e]: e for e in EM}[ch.rsplit(" ", 1)[0]]]
    st.markdown('<span class="muted">Diurutkan dari keyakinan model tertinggi.</span>', unsafe_allow_html=True)
    if view.empty:
        ui.note("ok", "Tidak ada ulasan yang menunggu balasan.")
    for _, r in view.head(12).iterrows():
        a, b, c, d_ = st.columns([1.1, 4.2, 1.2, 0.9], vertical_alignment="center")
        a.markdown(ui.badge(r.emotion), unsafe_allow_html=True)
        b.markdown(r.text if len(r.text) < 160 else r.text[:157] + "…")
        c.markdown(f'<span style="font-variant-numeric:tabular-nums">{ui.pct(r.confidence)}</span>', unsafe_allow_html=True)
        if d_.button("Buka", key=f"o{r.pid}", use_container_width=True):
            S.open_pid = int(r.pid)
    op = S.open_pid
    if op is not None and (D.pid == op).any():
        r = D[D.pid == op].iloc[0]
        st.divider()
        st.markdown(f"**Ulasan #{int(r.rid)}** · {ui.badge(r.emotion, ' ' + ui.pct(r.confidence))} · {r['product'] or 'tanpa produk'}", unsafe_allow_html=True)
        w = db.words_of(op)
        if w.empty:
            if st.button("Cari kata pemicu (LIME, sekitar 5 detik)"):
                P = runtime.load_predictor()
                db.save_explanation(op, P.explain(r.text, EM.index(r.emotion))); st.rerun()
            st.markdown(f'<div style="font-size:1.1rem">{r.text}</div>', unsafe_allow_html=True)
        else:
            ex = list(zip(w.word, w.weight))
            st.markdown(f'<div style="font-size:1.15rem;line-height:1.9">{ui.highlight(r.text, ex, r.emotion)}</div>', unsafe_allow_html=True)
        x1, x2, _ = st.columns([1.2, 1, 3])
        if x1.button("Tandai sudah dibalas", type="primary"):
            db.mark_replied(int(r.rid)); S.open_pid = None; st.rerun()
        if x2.button("Tutup"):
            S.open_pid = None; st.rerun()
