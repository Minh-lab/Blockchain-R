import base64
from html import escape
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from data.demo import TOKENS
from valuation.engine import WEIGHTS, evaluate

HERE = Path(__file__).parent
PAGES = {
    "valuation": ("Định giá token", "bar_chart"),
    "fundamentals": ("Phân tích cơ bản", "layers"),
    "onchain": ("Dữ liệu on-chain", "hub"),
    "sector": ("So sánh ngành", "table_chart"),
    "watch": ("Danh sách theo dõi", "bookmark"),
}


def number(value, digits=2):
    if value is None:
        return "—"
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def icon(symbol):
    raw = (HERE / "icons" / f"{symbol.lower()}.svg").read_bytes()
    return "data:image/svg+xml;base64," + base64.b64encode(raw).decode()


def choose(key, value):
    st.session_state[key] = value


def sidebar():
    with st.sidebar:
        st.html('<div class="br-brand"><i>R</i> Blockchain-R</div>')
        for key, (label, glyph) in PAGES.items():
            st.button(label, icon=f":material/{glyph}:", width="stretch", key=f"nav_{key}",
                      on_click=choose, args=("page", key))
        st.divider()
        query = st.text_input("Tìm token", placeholder="Tìm token", icon=":material/search:",
                              label_visibility="collapsed").strip().casefold()
        matches = [s for s,t in TOKENS.items() if query in f"{s} {t.name}".casefold()]
        for symbol in matches:
            st.button(f"{TOKENS[symbol].name}　{symbol}", key=f"coin_{symbol}", width="stretch",
                      on_click=choose, args=("symbol", symbol))
        if not matches:
            st.caption("Không tìm thấy token phù hợp.")


def table(headers, rows):
    head = "".join(f"<th>{escape(str(label))}</th>" for label in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in row) + "</tr>" for row in rows)
    st.html(f'<table class="br-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')


def chart(estimates):
    vals = list(estimates.values())
    max_value = max(v for v in vals if v is not None)
    fig = go.Figure(go.Bar(
        x=vals, y=list(estimates), orientation="h", width=.59,
        marker_color=["#075bf0", "#1799f6", "#68bef8"],
        text=[number(v) for v in vals], textposition="outside", cliponaxis=False,
        hovertemplate="%{y} · %{text} tỷ USD<extra></extra>",
    ))
    fig.update_layout(height=195, margin=dict(l=110,r=24,t=4,b=48), showlegend=False,
                      font=dict(size=14,color="#20242a"), paper_bgcolor="white",plot_bgcolor="white",
                      xaxis=dict(range=[0,max_value*1.23],title="Vốn hóa (tỷ USD)",showgrid=False,
                                 zeroline=True,zerolinecolor="#bbc2ca"),
                      yaxis=dict(autorange="reversed",fixedrange=True,automargin=True))
    st.plotly_chart(fig,theme=None,width="stretch",config={"displayModeBar":False,"responsive":True})


def dashboard(symbol, token):
    estimates, total, penalty, adjusted, fair, spread = evaluate(token)
    fair_label = "—" if fair is None else number(fair) + " USD"
    spread_label = "—" if spread is None else ("+" if spread > 0 else "") + number(spread,1) + "%"
    cards = [("Giá thị trường",number(token.price)+" USD"),("Giá hợp lý",fair_label),("Chênh lệch",spread_label)]
    st.html('<div class="br-kpis">'+''.join(
        f'<div class="br-kpi"><span>{label}</span><b class="{("br-blue" if i==2 else "")}">{value}</b></div>'
        for i,(label,value) in enumerate(cards))+'</div>')
    if fair is None:
        st.info("Thiếu khối lượng giao dịch on-chain để tính NVT. Chưa có giá hợp lý tổng hợp và Spread.")
    left,right = st.columns([1.65,1],gap="small")
    with left, st.container(key="chart"):
        st.html('<div class="br-heading">Vốn hóa theo mô hình</div><div class="br-unit">Đơn vị: tỷ USD</div>')
        chart(estimates)
    with right, st.container(key="adjust"):
        def cap(value):
            return "—" if value is None else number(value)+" tỷ USD"
        st.html(f'<div class="br-heading">Điều chỉnh pha loãng</div><dl class="br-dl">'
                f'<div><dt>Vốn hóa gộp</dt><dd>{cap(total)}</dd></div>'
                f'<div><dt>Hệ số phạt</dt><dd>{number(penalty*100,1)}%</dd></div>'
                f'<div><dt>Sau điều chỉnh</dt><dd class="br-blue">{cap(adjusted)}</dd></div></dl>')
    table(["Đầu vào","Giá trị","Đơn vị"], [
        ("Cung lưu hành", number(token.supply,0), "triệu "+symbol),
        ("Doanh thu năm", number(token.revenue,0),"triệu USD"),
        ("Giao dịch on-chain mỗi ngày",number(token.volume,0),"triệu USD"),
    ])


def render_home():
    st.session_state.setdefault("page","valuation")
    st.session_state.setdefault("symbol","UNI")
    st.session_state.setdefault("watchlist",[])
    sidebar()
    symbol, page = st.session_state.symbol, st.session_state.page
    token = TOKENS[symbol]
    rules = (HERE/"style.css").read_text()
    for s in TOKENS:
        rules += f'.st-key-coin_{s} button::before{{content:"";width:25px;height:25px;flex:none;background:url("{icon(s)}") center/contain no-repeat}}'
    rules += f'.st-key-nav_{page} button,.st-key-coin_{symbol} button{{background:#eeeeef!important;font-weight:650}}'
    st.html("<style>"+rules+"</style>")
    st.html(f'<div class="br-title" role="heading" aria-level="1">{PAGES[page][0]}</div>'
            f'<div class="br-token"><img src="{icon(symbol)}" width="46" alt=""><strong>{token.name}</strong>'
            f'<span class="br-ticker">{symbol}</span><span class="br-network">Ethereum / {token.sector}</span>'
            '<span class="br-demo">Dữ liệu minh họa ⓘ</span></div>')
    if page == "valuation":
        dashboard(symbol,token)
    elif page == "fundamentals":
        table(["Chỉ số","Giá trị"],[("Vốn hóa thị trường",number(token.price*token.supply/1000)+" tỷ USD"),
            ("FDV",number(token.fdv)+" tỷ USD"),("Doanh thu năm",number(token.revenue,0)+" triệu USD"),
            ("P/S trung vị ngành",number(token.ps,0)+" lần")])
    elif page == "onchain":
        table(["Chỉ số","Giá trị"],[("Khối lượng on-chain mỗi ngày","Thiếu dữ liệu" if token.volume is None else number(token.volume,0)+" triệu USD"),
            ("Tổng giá trị khóa (TVL)","Thiếu dữ liệu" if token.tvl is None else number(token.tvl)+" tỷ USD")])
    elif page == "sector":
        table(["Nhóm ngành","So sánh ngành","NVT","DCF"],
              [(name,*(f"{w:.0%}" for w in weights)) for name,weights in WEIGHTS.items()])
    else:
        watch = st.session_state.watchlist
        saved = symbol in watch
        if st.button(("Bỏ theo dõi " if saved else "Theo dõi ")+symbol):
            if saved:
                watch.remove(symbol)
            else:
                watch.append(symbol)
            st.rerun()
        if watch:
            table(["Token","Giá thị trường"],[(s,number(TOKENS[s].price)+" USD") for s in watch])
        else:
            st.caption("Danh sách theo dõi của phiên này đang trống.")
