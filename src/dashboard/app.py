"""Dashboard Chế độ 1 — xem kết quả nghiên cứu đã có (CHỈ ĐỌC).

Chạy từ thư mục gốc dự án:
    .venv\\Scripts\\streamlit.exe run src/dashboard/app.py

Dashboard chỉ đọc các run đã ghim trong ``registry.py`` (kiểm SHA-256 trước khi dùng). Không gọi API, không đọc
``.env``, không chạy lại pipeline, không ghi file.
"""
from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:  # cho phép `streamlit run src/dashboard/app.py` import gói `src`
    sys.path.insert(0, str(_ROOT))

import streamlit as st  # noqa: E402

from src.dashboard import loaders as L  # noqa: E402
from src.dashboard import registry as reg  # noqa: E402
from src.dashboard import views as V  # noqa: E402

st.set_page_config(page_title="Phân cụm tương quan cổ phiếu — kết quả nghiên cứu", layout="wide")


@st.cache_resource(show_spinner="Đang kiểm SHA-256 các nguồn…")
def get_sources() -> L.Sources:
    """Một đối tượng nguồn dùng chung; bytes đã kiểm được giữ trong RAM (không ghi đĩa)."""
    return L.Sources()


def sidebar(src: L.Sources) -> V.Ctx | None:
    st.sidebar.header("Bộ lọc")
    case = st.sidebar.selectbox("Case", reg.CASES, index=reg.CASES.index("resid_bear_2022"),
                                format_func=reg.case_label, key="f_case")
    k = st.sidebar.slider("K (số cụm)", 2, 10, reg.PRIMARY_K, key="f_k")
    try:
        syms = list(L.main_symbols(src)["symbol"])
        univ = L.universe(src, syms)
    except L.SourceError as e:
        V.refuse(e)
        return None
    symbol = st.sidebar.selectbox("Mã cổ phiếu", ["(không chọn)"] + sorted(syms), key="f_symbol")
    boards = st.sidebar.multiselect("Sàn", ["HOSE", "HNX", "UPCOM"], default=["HOSE", "HNX", "UPCOM"], key="f_boards")
    bank_only = st.sidebar.checkbox(f"Chỉ ngân hàng ICB {reg.BANK_ICB}", value=False, key="f_bank")
    st.sidebar.divider()
    if st.sidebar.button("Kiểm tra lại SHA-256 (xóa bộ nhớ đệm)"):
        st.cache_resource.clear()
        st.rerun()
    st.sidebar.caption("Chế độ chỉ đọc · dữ liệu SSI đã thu thập · không gọi API · không chạy lại pipeline.")
    return V.Ctx(src=src, case=case, k=k, symbol=None if symbol == "(không chọn)" else symbol,
                 boards=boards or ["HOSE", "HNX", "UPCOM"], bank_only=bank_only, univ=univ)


def main() -> None:
    src = get_sources()
    ctx = sidebar(src)
    pages = [
        ("Tổng quan và nguồn gốc", V.page_overview, "tong-quan"),
        ("Dữ liệu và chất lượng", V.page_quality, "chat-luong"),
        ("Tương quan Raw và Residual", V.page_correlation, "tuong-quan"),
        ("So sánh Bear 2022 và Normal 2024", V.page_periods, "bear-normal"),
        ("Phân cụm P1", V.page_p1, "p1"),
        ("Độ ổn định P2-A", V.page_p2a, "p2a"),
        ("Độ nhạy benchmark P2-B", V.page_p2b, "p2b"),
        ("So sánh và kết luận", V.page_conclusion, "ket-luan"),
    ]

    def make(fn):
        def run():
            if ctx is None:
                st.error("Không tải được danh sách mã / universe đã ghim; Dashboard dừng hiển thị.")
                return
            fn(ctx)
        run.__name__ = fn.__name__
        return run

    nav = st.navigation([st.Page(make(fn), title=t, url_path=u, default=(i == 0))
                         for i, (t, fn, u) in enumerate(pages)])
    nav.run()


main()
