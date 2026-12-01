"""Tám trang của Dashboard Chế độ 1. Chỉ HIỂN THỊ giá trị đã lưu trong output đã ghim.

Mọi bảng/biểu đồ lấy số từ ``loaders.Sources`` (đã kiểm SHA-256). Các thao tác ở đây chỉ là lọc, sắp xếp, đếm để
vẽ (ví dụ histogram), không ước lượng lại tương quan, không phân cụm lại, không Bootstrap, không gán nhãn mới.
"""
from __future__ import annotations

from dataclasses import dataclass

import altair as alt
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from src.dashboard import loaders as L  # noqa: E402
from src.dashboard import registry as reg  # noqa: E402

# ============================================================================ văn bản cố định
LIMITATIONS = [
    "Chỉ có hai cửa sổ thời gian (Bear 2022: 214 phiên; Normal 2024: 250 phiên); không khái quát cho giai đoạn khác.",
    "Mẫu 300 cổ phiếu chọn theo proxy thanh khoản tới 25/11/2026 → có thiên lệch lựa chọn, sống sót và nhìn trước; "
    "mã ICB là snapshot năm 2026.",
    "Nhánh Residual dùng mô hình một nhân tố, hệ số tĩnh, benchmark VNINDEX; P2-B chỉ thử một benchmark thay thế (B1-LOO).",
    "Tương quan Pearson pairwise-complete (tối thiểu 60 phiên chung) → ma trận không bảo đảm PSD.",
    "Kết quả phụ thuộc đặc tả: average linkage, K cố định 2–10, quy tắc chọn cụm chứa lõi.",
    "P2-A: Bootstrap khối B = 300, L = 6, một seed → có sai số Monte Carlo; phân loại theo ngưỡng chốt trước.",
    "δ = 1/√n_min ở P2-B là ngưỡng thực dụng về độ lớn, KHÔNG phải kiểm định thống kê.",
    "Không suy luận nhân quả, không dự báo, không phải khuyến nghị đầu tư.",
]

REVIEW_STATUS = [
    ("P2-A", "Bốn run đạt cổng kiểm nội dung trước công bố. Codex đã review sau pilot; biên bản review nằm ngoài dự án "
             "(theo báo cáo P2-A cuối)."),
    ("P2-B", "Hai run đạt cổng nội dung (tính lại toàn bộ B0/B1) trước công bố. Review sau triển khai do chính tác giả code "
             "thực hiện (không độc lập): PASS WITH CONDITIONS, 3 điều kiện về diễn giải."),
    ("P2-B — Codex", "Average linkage được kiểm tra độc lập 32 bước gộp từ K=10 xuống K=2. Chưa tái tạo độc lập toàn bộ "
                     "các bước từ 300 singleton xuống K=10. Codex chưa xác minh độc lập bộ 33 mutation."),
    ("Chung", "Không có thành phần nào được tuyên bố là đã review độc lập tuyệt đối."),
]

NO_CAUSAL = ("Các số liệu dưới đây là **mô tả**. Không diễn giải thành quan hệ nhân quả, ý nghĩa thống kê hay "
             "khuyến nghị đầu tư.")


# ============================================================================ ngữ cảnh & tiện ích
@dataclass
class Ctx:
    src: L.Sources
    case: str
    k: int
    symbol: str | None
    boards: list[str]
    bank_only: bool
    univ: pd.DataFrame  # symbol, board, icbCode, icbName, is_bank, is_core12

    @property
    def period(self) -> str:
        return self.case.split("_", 1)[1]

    @property
    def branch(self) -> str:
        return self.case.split("_", 1)[0]

    def keep(self) -> list[str]:
        u = self.univ
        m = u["board"].isin(self.boards)
        if self.bank_only:
            m &= u["is_bank"]
        return list(u.loc[m, "symbol"])

    def board_map(self) -> dict:
        return dict(zip(self.univ["symbol"], self.univ["board"]))


def cite(src: L.Sources, run_key: str, *rels: str) -> None:
    files = ", ".join(f"`{r}`" for r in rels)
    st.caption(f"Nguồn: run `{src.runs[run_key]['dir']}` — {files}")


def refuse(e: Exception) -> None:
    st.error(f"**Dữ liệu bị từ chối hiển thị.** {e}")


def guarded(fn):
    """Bọc một khối hiển thị: nếu nguồn bị từ chối (thiếu / sai SHA) thì báo lỗi và không hiển thị khối đó."""
    def wrap(*a, **k):
        try:
            return fn(*a, **k)
        except L.SourceError as e:
            refuse(e)
        except KeyError as e:
            refuse(L.SourceError(f"Khối này thiếu trường hoặc khóa dữ liệu bắt buộc: {e}."))
    return wrap


def group_of(u: pd.DataFrame) -> pd.Series:
    return np.where(u["is_core12"], "12 ngân hàng lõi", np.where(u["is_bank"], "Ngân hàng ICB khác", "Phi ngân hàng"))


def fmt_frac(x: float, nd: int = 6) -> str:
    return f"{x:.{nd}f}"


def heatmap(m: pd.DataFrame, title: str, vmin=-1.0, vmax=1.0, cmap="RdBu_r", bounds: list[int] | None = None,
            label: str = "ρ", show_ticks: bool | None = None, selected_pair: tuple[str, str] | None = None):
    n = len(m)
    figsize = (10, 8) if selected_pair is not None else ((7.5, 6.5) if n > 40 else (6, 5))
    fig, ax = plt.subplots(figsize=figsize)
    im = ax.imshow(m.to_numpy(), vmin=vmin, vmax=vmax, cmap=cmap, interpolation="nearest")
    show = (n <= 40) if show_ticks is None else show_ticks
    if show:
        ax.set_xticks(range(n), m.columns, rotation=90, fontsize=7)
        ax.set_yticks(range(n), m.index, fontsize=7)
    else:
        ax.set_xticks([]); ax.set_yticks([])
    for b in bounds or []:
        ax.axhline(b - 0.5, color="black", lw=0.6); ax.axvline(b - 0.5, color="black", lw=0.6)
    if selected_pair is not None:
        row, col = (m.index.get_loc(symbol) for symbol in selected_pair)
        ax.axhline(row, color="#334155", linewidth=0.75, linestyle="--")
        ax.axvline(col, color="#334155", linewidth=0.75, linestyle="--")
        ax.scatter([col], [row], marker="s", s=85, facecolors="none", edgecolors="#172554", linewidths=1.5)
        if not show:
            ax.set_xticks([col], [selected_pair[1]], fontsize=10)
            ax.set_yticks([row], [selected_pair[0]], fontsize=10)
        ax.set_xlabel("Mã cột")
        ax.set_ylabel("Mã hàng")
    ax.set_title(title, fontsize=10)
    bar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label=label)
    if selected_pair is not None:
        bar.set_ticks([-1, -0.5, 0, 0.5, 1])
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def hist_df(values: dict[str, np.ndarray], bins: np.ndarray) -> pd.DataFrame:
    rows = []
    for name, v in values.items():
        cnt, edges = np.histogram(v, bins=bins)
        for c, lo, hi in zip(cnt, edges[:-1], edges[1:]):
            rows.append({"nhóm": name, "từ": lo, "đến": hi, "số_cặp": int(c)})
    return pd.DataFrame(rows)


_CORR_BRANCH_SCALE = alt.Scale(domain=["Raw", "Residual"], range=["#174A7E", "#79ADD4"])


def hist_chart(df: pd.DataFrame, xtitle: str, *, domain: tuple[int, int], title: str, comparison: bool = False):
    return alt.Chart(df).mark_bar(opacity=0.55).encode(
        x=alt.X("từ:Q", title=xtitle, scale=alt.Scale(domain=list(domain)), axis=alt.Axis(format=".1f")),
        x2="đến:Q", y=alt.Y("số_cặp:Q", title="Số cặp", stack=None),
        color=alt.Color("nhóm:N", title=None, scale=_CORR_BRANCH_SCALE, legend=alt.Legend(orient="top"))
        if comparison else alt.value("#64748B"),
        tooltip=["nhóm", alt.Tooltip("từ:Q", format=".2f"), alt.Tooltip("đến:Q", format=".2f"), "số_cặp"]
    ).properties(height=300, title=title)


# ============================================================================ 1. Tổng quan & nguồn gốc
def page_overview(ctx: Ctx):
    st.title("Tổng quan và nguồn gốc dữ liệu")
    st.markdown(
        "Dashboard **chỉ đọc** kết quả đã có của dự án phân cụm tương quan 300 cổ phiếu Việt Nam (dữ liệu SSI), "
        "hai cửa sổ **Bear 2022** và **Normal 2024**, hai nhánh **Raw** (lợi suất log) và **Residual** "
        "(phần dư mô hình thị trường VNINDEX).\n\n"
        "- **P1:** phân cụm phân cấp average linkage trên d = √(2(1−ρ)), K = 2–10.\n"
        "- **P2-A:** độ ổn định phân cụm bằng Bootstrap khối (B = 300, L = 6).\n"
        "- **P2-B:** độ nhạy của nhánh Residual khi đổi benchmark VNINDEX (B0) sang B1-LOO.\n\n"
        "Dashboard không gọi API, không đọc `.env`, không chạy lại pipeline và không ghi file.")
    st.info(NO_CAUSAL)

    st.subheader("Kiểm tra SHA-256 các nguồn bắt buộc")
    res = ctx.src.verify_all()
    ok = int((res["trạng_thái"] == "Đạt").sum())
    bad = len(res) - ok
    c1, c2, c3 = st.columns(3)
    c1.metric("File bắt buộc", len(res))
    c2.metric("Đạt", ok)
    c3.metric("Từ chối", bad)
    if bad:
        st.error("Có nguồn bị từ chối; các khối dùng nguồn đó sẽ không hiển thị.")
        st.dataframe(res[res["trạng_thái"] != "Đạt"], hide_index=True)
    else:
        st.success("Toàn bộ file bắt buộc khớp SHA-256 đã ghim.")
    rows = []
    for key, spec in ctx.src.runs.items():
        sub = res[res["nhóm"] == key]
        created = "—"
        try:
            man = ctx.src.json(key, "manifest.json")
            created = man.get("created_utc") or "—"
            if created == "—" and "metadata/run_config.json" in ctx.src.required.get(key, ()):
                created = ctx.src.json(key, "metadata/run_config.json").get("created_utc", "—")
        except L.SourceError:
            pass
        rows.append({"khóa": key, "giai_đoạn": spec["phase"], "run": spec["dir"], "tạo_lúc_UTC": created,
                     "file_đạt": f"{int((sub['trạng_thái'] == 'Đạt').sum())}/{len(sub)}",
                     "SHA256SUMS_ghim": spec["sums_sha256"][:16] + "…"})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.markdown("**File đứng riêng (ghim SHA trực tiếp)**")
    st.dataframe(pd.DataFrame([{"khóa": k, "mô_tả": v["desc"], "đường_dẫn": v["path"], "SHA_ghim": v["sha256"][:16] + "…",
                                "trạng_thái": res.loc[res["nhóm"] == k, "trạng_thái"].iloc[0]}
                               for k, v in ctx.src.standalone.items()]), hide_index=True)
    with st.expander("Chi tiết từng file đã kiểm"):
        st.dataframe(res, hide_index=True)
    show_limits()


def show_limits():
    st.subheader("Giới hạn nghiên cứu")
    st.markdown("\n".join(f"- {x}" for x in LIMITATIONS))
    st.subheader("Trạng thái review")
    st.dataframe(pd.DataFrame(REVIEW_STATUS, columns=["phạm_vi", "trạng_thái"]), hide_index=True)


# ============================================================================ 2. Dữ liệu & chất lượng
def page_quality(ctx: Ctx):
    st.title("Dữ liệu và chất lượng dữ liệu")
    p = ctx.period
    st.markdown(f"Cửa sổ đang xem: **{reg.PERIOD_LABEL[p]}** (đổi ở thanh bên). Lợi suất log hằng ngày, không nội suy, "
                "không điền giá cho phiên thiếu.")
    _quality_summary(ctx, p)
    _quality_by_symbol(ctx, p)
    _quality_flags(ctx)


@guarded
def _quality_summary(ctx: Ctx, p: str):
    q = ctx.src.json("rc", f"metadata/main_{p}_quality.json")
    c = st.columns(5)
    c[0].metric("Số mã", q["symbols"])
    c[1].metric("Số phiên", q["calendar_sessions"])
    c[2].metric("Ô hợp lệ", f"{q['valid_obs']:,}".replace(",", "."))
    c[3].metric("Ô thiếu", q["missing_obs"])
    c[4].metric("Tỷ lệ hợp lệ", f"{q['valid_share']*100:.4f}%")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Ô thiếu theo nguyên nhân**")
        mb = pd.DataFrame(list(q["missing_by_status"].items()), columns=["nguyên_nhân", "số_ô"])
        st.altair_chart(alt.Chart(mb).mark_bar().encode(x=alt.X("số_ô:Q"), y=alt.Y("nguyên_nhân:N", sort="-x"),
                                                         tooltip=["nguyên_nhân", "số_ô"]).properties(height=220))
    with col2:
        st.markdown("**Thống kê lợi suất log (toàn bộ ô hợp lệ)**")
        s = q["log_return_stats"]
        st.dataframe(pd.DataFrame([{"chỉ_số": k, "giá_trị": v} for k, v in s.items()]), hide_index=True)
    st.markdown("**Cờ kiểm tra khác**")
    keys = ["symbols_with_missing", "symbols_with_outlier_any", "symbols_with_abs_gt_16", "obs_abs_simple_gt_16",
            "obs_robust_z", "obs_board_band", "duplicate_symbol_date", "nonfinite_returns"]
    st.dataframe(pd.DataFrame([{"chỉ_số": k, "giá_trị": q.get(k)} for k in keys]), hide_index=True)
    st.caption("Giá trị ngoại lai chỉ được gắn cờ để mô tả; dữ liệu không bị sửa.")
    cite(ctx.src, "rc", f"metadata/main_{p}_quality.json")


@guarded
def _quality_by_symbol(ctx: Ctx, p: str):
    st.subheader("Chất lượng theo mã")
    rel = f"metadata/main_{p}_quality_by_symbol.csv"
    q = ctx.src.csv("rc", rel, required_columns=("symbol", "missing"), dtype={"symbol": str})
    q = q.merge(ctx.univ[["symbol", "board", "icbCode", "is_bank"]], on="symbol", how="left")
    q = q[q["symbol"].isin(ctx.keep())]
    if ctx.symbol:
        st.markdown(f"Mã đang chọn: **{ctx.symbol}**")
        selected = q[q["symbol"] == ctx.symbol]
        if selected.empty:
            st.info(f"Mã {ctx.symbol} không có trong kết quả của bộ lọc hiện tại. Hãy đổi mã hoặc bộ lọc sàn/ngành.")
        else:
            st.dataframe(selected, hide_index=True)
    only_missing = st.checkbox("Chỉ hiện mã có ô thiếu", value=False, key="q_only_missing")
    if only_missing:
        q = q[q["missing"] > 0]
    if q.empty:
        st.info("Không có mã có ô thiếu. Bỏ chọn «Chỉ hiện mã có ô thiếu» để xem các mã trong bộ lọc."
                if only_missing else "Không có mã phù hợp. Hãy đổi bộ lọc sàn hoặc lựa chọn chỉ ngân hàng.")
    else:
        st.dataframe(q.sort_values(["missing", "symbol"], ascending=[False, True]), hide_index=True, height=360)
    cite(ctx.src, "rc", rel)


@guarded
def _quality_flags(ctx: Ctx):
    st.subheader("Cờ chất lượng dữ liệu đã duyệt")
    f = L.quality_flags(ctx.src)
    rows = []
    for x in f["flags"]:
        rows.append({"mã": x.get("symbol"), "cờ": x.get("flag"),
                     "ngày": x.get("trading_date") or ", ".join(x.get("dates", [])),
                     "chi_tiết / chính_sách": x.get("detail") or x.get("policy")})
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    else:
        st.info("Nguồn đã lưu không ghi nhận cờ chất lượng nào.")
    st.caption(f"Nguồn: `{ctx.src.standalone['quality_flags']['path']}` (duyệt {f.get('approved_by_owner', '—')})")


# ============================================================================ 3. Raw vs Residual
def page_correlation(ctx: Ctx):
    st.title("Tương quan Raw và Residual")
    p = ctx.period
    st.markdown(f"Cửa sổ: **{reg.PERIOD_LABEL[p]}**. Nhánh cho heatmap và tra cứu mã: **{reg.BRANCH_LABEL[ctx.branch]}**.")
    st.info(NO_CAUSAL)
    summary, distribution, groups, heat, method = st.tabs([
        "Tổng quan", "Phân phối và thay đổi", "Sàn và nhóm", "Heatmap và tra cứu", "Mô hình và độ tin cậy",
    ])
    with summary:
        _corr_analysis(ctx, p)
    with distribution:
        _corr_hist(ctx, p)
    with groups:
        _corr_exchange(ctx, p)
    with heat:
        _corr_heatmap(ctx, p, ctx.branch)
        _corr_symbol(ctx, p)
    with method:
        _market_model_view(ctx, p)
        _corr_summary(ctx, p)


def _corr_pairs(ctx: Ctx, p: str, symbols: list[str]) -> pd.DataFrame:
    """Một hàng mỗi cặp không thứ tự, căn theo mã trước khi so hai nhánh."""
    cols = {}
    for branch in reg.BRANCHES:
        matrix = ctx.src.matrix("pc", f"correlation/{p}_{branch}_pearson.csv")
        keep = [s for s in symbols if s in matrix.index]
        i, j = np.triu_indices(len(keep), k=1)
        codes = np.asarray(keep)
        values = matrix.loc[keep, keep].to_numpy()[i, j]
        index = pd.MultiIndex.from_arrays([codes[i], codes[j]], names=["mã_a", "mã_b"])
        cols[reg.BRANCH_LABEL[branch]] = pd.Series(values, index=index).where(np.isfinite(values))
    return pd.DataFrame(cols)


def _corr_stats(values: pd.Series) -> pd.Series:
    values = values.dropna()
    q = values.quantile([0.25, 0.75])
    return pd.Series({
        "Số cặp hợp lệ": len(values), "Trung bình": values.mean(), "Trung vị": values.median(),
        "Độ lệch chuẩn": values.std(ddof=1), "Nhỏ nhất": values.min(), "Lớn nhất": values.max(),
        "P25": q.loc[0.25], "P75": q.loc[0.75],
        "Cặp dương (%)": 100 * values.gt(0).mean(), "Cặp âm (%)": 100 * values.lt(0).mean(),
    })


@guarded
def _corr_analysis(ctx: Ctx, p: str):
    st.subheader("Tương quan trên các cặp chung")
    symbols = sorted(ctx.keep())
    pairs = _corr_pairs(ctx, p, symbols)
    stats = pd.DataFrame({branch: _corr_stats(pairs[branch]) for branch in pairs})
    if not stats.loc["Số cặp hợp lệ"].any():
        st.info("Không có cặp tương quan hợp lệ. Hãy mở rộng bộ lọc sàn hoặc ngành.")
        return
    both = pairs.dropna()
    if both.empty:
        st.warning("Thiếu cặp chung để so sánh hai nhánh.")
    else:
        means = both.mean()
        d = both["Residual"] - both["Raw"]
        average_change = d.mean()
        cards = st.columns(5)
        for col, label, value in zip(cards, ["Cặp hợp lệ", "Mean Raw", "Mean Residual", "Δ Mean", "Cặp có ρ giảm"],
                                     [f"{len(both):,}".replace(",", "."), f"{means['Raw']:.4f}",
                                      f"{means['Residual']:.4f}", f"{average_change:+.4f}", f"{d.lt(0).mean():.1%}"]):
            col.metric(label, value, border=True)
        st.caption(f"{len(symbols)} mã sau lọc sàn/ngân hàng. KPI dùng cặp có hệ số ở cả hai nhánh. Δ Mean = Residual − Raw.")
        direction = "thấp hơn" if average_change < 0 else "cao hơn" if average_change > 0 else "bằng"
        st.markdown(f"Trung bình hệ số Residual **{direction}** Raw trên cùng tập cặp. "
                    f"Trung vị độ lớn thay đổi là **{d.abs().median():.4f}**.")
        if len(both) > 1:
            spreads = both.std(ddof=1)
            st.caption(f"Độ lệch chuẩn mẫu Raw → Residual: {spreads['Raw']:.4f} → {spreads['Residual']:.4f}. "
                       "Thay đổi hệ số ảnh hưởng khoảng cách đầu vào của P1. Đánh giá chất lượng cụm cần chỉ số phân cụm.")
    with st.expander("Thống kê mô tả theo từng nhánh", expanded=True):
        stats["Residual − Raw"] = stats["Residual"] - stats["Raw"]
        st.dataframe(stats.round(4), width="stretch")
        st.caption("Mỗi nhánh dùng các cặp hợp lệ riêng và bỏ đường chéo. Độ lệch chuẩn mẫu cần ít nhất hai cặp. "
                   "Chênh lệch tỷ lệ tính bằng điểm phần trăm.")
        cite(ctx.src, "pc", *(f"correlation/{p}_{b}_pearson.csv" for b in reg.BRANCHES))


@guarded
def _corr_summary(ctx: Ctx, p: str):
    st.subheader("Khoảng tin cậy Bootstrap")
    ci = ctx.src.csv("pc", "bootstrap/summary_ci.csv",
                    required_columns=("period", "data", "stat", "point", "ci_low", "ci_high", "L", "B"))
    ci = ci[ci["period"] == p].copy()
    ci["Nhánh"] = ci["data"].map(reg.BRANCH_LABEL)
    cite(ctx.src, "pc", "bootstrap/summary_ci.csv")
    valid = ci.dropna(subset=["point", "ci_low", "ci_high"])
    st.caption("CI percentile 95% từ moving block bootstrap không vòng trên mẫu chính toàn kỳ. "
               "L là số phiên mỗi khối, B là số lần lấy mẫu lại. Bộ lọc sàn/ngành không áp dụng cho CI lưu sẵn.")
    if not ci.empty:
        with st.expander("Ước lượng, cận CI và tham số B/L"):
            st.dataframe(ci, hide_index=True, column_order=["Nhánh", "stat", "point", "ci_low", "ci_high", "B", "L"],
                         column_config={"stat": "Chỉ tiêu", "point": st.column_config.NumberColumn("Ước lượng", format="%.4f"),
                                        "ci_low": st.column_config.NumberColumn("Cận dưới", format="%.4f"),
                                        "ci_high": st.column_config.NumberColumn("Cận trên", format="%.4f")})
    if valid.empty:
        st.warning("Thiếu thống kê điểm hoặc cận bootstrap để vẽ khoảng tin cậy cho kỳ này.")
        return
    if len(valid) < len(ci):
        st.warning(f"{len(ci) - len(valid)} dòng thiếu điểm hoặc cận bootstrap, nên chỉ xuất hiện trong bảng.")
    st.caption("Chấm là ước lượng điểm. Vạch ngang nối cận dưới và cận trên của CI.")
    base = alt.Chart(valid).encode(y=alt.Y("Nhánh:N", title=None, sort=["Raw", "Residual"]),
                                  color=alt.Color("Nhánh:N", scale=_CORR_BRANCH_SCALE, legend=None),
                                  tooltip=["stat", *[alt.Tooltip(f"{c}:Q", format=".4f")
                                                     for c in ("point", "ci_low", "ci_high")], "B", "L"])
    ch = (base.mark_rule(strokeWidth=3).encode(x=alt.X("ci_low:Q", title="Giá trị (ρ hoặc tỷ lệ 0–1)"), x2="ci_high:Q")
          + base.mark_point(filled=True, size=115).encode(x="point:Q")
          ).properties(height=94).facet(row=alt.Row("stat:N", title=None, header=alt.Header(labelAngle=0)))
    st.altair_chart(ch)
    with st.expander("Tóm tắt phân bố đã lưu trên mẫu chính"):
        s = ctx.src.csv("pc", "correlation/summary_raw_vs_resid.csv")
        summary = s[s["period"] == p]
        if summary.empty:
            st.warning(f"Không tìm thấy thống kê tương quan đã lưu cho {reg.PERIOD_LABEL[p]}.")
        else:
            st.dataframe(summary, hide_index=True)
        cite(ctx.src, "pc", "correlation/summary_raw_vs_resid.csv")


@guarded
def _corr_hist(ctx: Ctx, p: str):
    st.subheader("Phân bố tương quan Pearson theo cặp")
    pairs = _corr_pairs(ctx, p, sorted(ctx.keep()))
    vals = {branch: values.dropna().to_numpy() for branch, values in pairs.items()}
    missing_branches = [branch for branch, values in vals.items() if not len(values)]
    if missing_branches:
        st.warning(f"Không có hệ số Pearson cặp mã để vẽ phân bố cho {', '.join(missing_branches)}. "
                   "Hãy kiểm tra số mã trong bộ lọc.")
    available = {branch: values for branch, values in vals.items() if len(values)}
    if available:
        st.altair_chart(hist_chart(hist_df(available, np.linspace(-1, 1, 61)), "ρ Pearson",
                                   domain=(-1, 1), title="Tần suất hệ số theo nhánh", comparison=True))
        boxes = pairs[list(available)].apply(_corr_stats).T.reset_index(names="Nhánh")
        base = alt.Chart(boxes).encode(y=alt.Y("Nhánh:N", title=None),
                                      color=alt.Color("Nhánh:N", scale=_CORR_BRANCH_SCALE, legend=None),
                                      tooltip=["Nhánh", *[alt.Tooltip(f"{c}:Q", format=".4f")
                                                         for c in ("Nhỏ nhất", "P25", "Trung vị", "P75", "Lớn nhất")]])
        x = alt.X("Nhỏ nhất:Q", title="ρ Pearson", scale=alt.Scale(domain=[-1, 1]))
        st.altair_chart((base.mark_rule().encode(x=x, x2="Lớn nhất:Q")
                         + base.mark_bar(size=22).encode(x="P25:Q", x2="P75:Q")
                         + base.mark_tick(size=24).encode(x="Trung vị:Q", color=alt.value("#172554"))
                         ).properties(height=125, title="Trung vị, khoảng tứ phân vị và biên"))
        st.caption("Hộp từ P25 tới P75, vạch đen là trung vị, râu tới giá trị nhỏ nhất/lớn nhất.")
    common = pairs.dropna()
    if common.empty:
        st.warning("Không có cặp đủ cả hai hệ số để vẽ mức thay đổi.")
    else:
        st.markdown("**Mức thay đổi theo từng cặp**")
        d = (common["Residual"] - common["Raw"]).to_numpy()
        st.altair_chart(hist_chart(hist_df({"Cặp chung": d}, np.linspace(-2, 2, 81)), "Δρ = Residual − Raw",
                                   domain=(-2, 2), title="Số cặp theo mức thay đổi"))
        st.caption(f"{len(d):,} cặp chung. Giá trị âm cho biết hệ số Residual thấp hơn Raw.")
    st.caption("Histogram vẽ trực tiếp từ các phần tử tam giác trên của ma trận đã lưu (không ước lượng lại).")
    cite(ctx.src, "pc", f"correlation/{p}_raw_pearson.csv", f"correlation/{p}_resid_pearson.csv")
    rows = []
    for b in reg.BRANCHES:
        c = ctx.src.json("pc", f"matrix_checks/{p}_{b}_checks.json")["pearson"]
        rows.append({"nhánh": reg.BRANCH_LABEL[b], "PSD": c["is_psd"], "số_trị_riêng_âm": c["n_negative_eigen"],
                     "trị_riêng_nhỏ_nhất": c["eigen_min"], "tỷ_trọng_trị_riêng_lớn_nhất": c["top_eigen_share"],
                     "hạng_số": c["numerical_rank"], "n_obs_min": c["n_obs_min_offdiag"], "T": c["T_max"]})
    st.markdown("**Kiểm tra ma trận Pearson**")
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption("Pearson pairwise-complete không bảo đảm PSD; ma trận KHÔNG được hiệu chỉnh.")
    cite(ctx.src, "pc", f"matrix_checks/{p}_raw_checks.json", f"matrix_checks/{p}_resid_checks.json")


@guarded
def _corr_exchange(ctx: Ctx, p: str):
    st.subheader("Tương quan nội bộ từng sàn và nhóm ngân hàng")
    u = ctx.univ[ctx.univ["symbol"].isin(ctx.keep())]
    pairs = _corr_pairs(ctx, p, sorted(u["symbol"]))
    rows = []
    for kind, group, members in [
        ("Sàn", board, u.loc[u["board"] == board, "symbol"]) for board in ("HOSE", "HNX", "UPCOM")
    ] + [
        ("Ngành", label, u.loc[u["is_bank"] == bank, "symbol"])
        for label, bank in (("Ngân hàng ICB", True), ("Ngoài ngân hàng ICB", False))
    ]:
        selected = pairs.loc[pairs.index.get_level_values(0).isin(members) & pairs.index.get_level_values(1).isin(members)]
        for branch in selected:
            rows.append({"Loại": kind, "Nhóm": group, "Nhánh": branch, "Số mã": len(members),
                         **_corr_stats(selected[branch]).to_dict()})
    stats = pd.DataFrame(rows)
    with st.expander("Bảng thống kê nội nhóm", expanded=True):
        primary = ["Nhóm", "Nhánh", "Số mã", "Số cặp hợp lệ", "Trung bình", "Trung vị", "Độ lệch chuẩn",
                   "P25", "P75", "Cặp dương (%)"]
        st.dataframe(stats, hide_index=True, column_order=primary,
                     column_config={c: st.column_config.NumberColumn(format="%.2f" if "%" in c else "%.4f")
                                    for c in primary[4:]}, row_height=34)
    st.caption("Chỉ tính cặp cùng nhóm, theo bộ lọc sàn/ngân hàng. Nhãn sàn và ngành lấy từ snapshot universe SSI. "
               "Ô trống cho biết không đủ cặp hợp lệ, hoặc dưới hai cặp đối với độ lệch chuẩn.")
    eligible = stats.dropna(subset=["Trung bình"])
    if eligible.empty:
        st.info("Không đủ cặp nội bộ để so sánh. Hãy mở rộng bộ lọc sàn hoặc ngành.")
    else:
        st.altair_chart(alt.Chart(eligible).mark_bar().encode(
            x=alt.X("Nhóm:N", title=None), xOffset="Nhánh:N", y=alt.Y("Trung bình:Q", title="ρ trung bình"),
            color=alt.Color("Nhánh:N", scale=_CORR_BRANCH_SCALE, legend=alt.Legend(orient="top")),
            tooltip=["Nhóm", "Nhánh", "Số mã", "Số cặp hợp lệ", alt.Tooltip("Trung bình:Q", format=".4f")]
        ).properties(height=280))
        for (kind, branch), frame in eligible.groupby(["Loại", "Nhánh"]):
            if len(frame) > 1:
                low = frame.loc[frame["Trung bình"].idxmin()]
                high = frame.loc[frame["Trung bình"].idxmax()]
                st.markdown(f"{kind} · {branch}: trung bình nội nhóm từ {low['Trung bình']:.4f} ({low['Nhóm']}) "
                         f"đến {high['Trung bình']:.4f} ({high['Nhóm']}). So sánh mang tính mô tả.")
    cite(ctx.src, "pc", *(f"correlation/{p}_{b}_pearson.csv" for b in reg.BRANCHES))
    st.markdown("**Đối chiếu cặp nhóm sàn trên mẫu chính toàn kỳ**")
    frames = []
    for b in reg.BRANCHES:
        d = ctx.src.csv("pc", f"correlation/{p}_{b}_by_exchange_group.csv")
        d.insert(0, "nhánh", reg.BRANCH_LABEL[b])
        frames.append(d)
    d = pd.concat(frames)
    st.altair_chart(alt.Chart(d).mark_bar().encode(
        x=alt.X("group:N", title="Cặp sàn"), xOffset="nhánh:N", y=alt.Y("mean:Q", title="ρ trung bình"),
        color=alt.Color("nhánh:N", title=None, scale=_CORR_BRANCH_SCALE, legend=alt.Legend(orient="top")),
        tooltip=["nhánh", "group", "count", alt.Tooltip("mean:Q", format=".4f"), alt.Tooltip("median:Q", format=".4f")]
    ).properties(height=260))
    with st.expander("Bảng chi tiết theo cặp sàn"):
        st.dataframe(d, hide_index=True, column_config={"group": "Cặp sàn", "count": "Số cặp",
                                                      "mean": st.column_config.NumberColumn("Trung bình", format="%.4f"),
                                                      "median": st.column_config.NumberColumn("Trung vị", format="%.4f")})
    cite(ctx.src, "pc", f"correlation/{p}_raw_by_exchange_group.csv", f"correlation/{p}_resid_by_exchange_group.csv")


@guarded
def _market_model_view(ctx: Ctx, p: str):
    st.subheader("Mô hình thị trường (VNINDEX) dùng để tạo nhánh Residual")
    rel = f"market_model/{p}_market_model_coefficients.csv"
    m = ctx.src.csv("pc", rel, required_columns=("symbol", "n", "alpha", "beta", "r2", "beta_se", "resid_std"),
                    dtype={"symbol": str})
    s = ctx.src.json("pc", f"market_model/{p}_market_model_summary.json")
    st.markdown(f"Benchmark **VNINDEX** · **{reg.PERIOD_LABEL[p]}**. Residual là phần lợi suất log nằm ngoài "
                "giá trị dự báo của hồi quy tuyến tính theo VNINDEX cho từng mã trong kỳ.")
    st.caption("β đo độ nhạy với VNINDEX; R² là tỷ phần biến thiên lợi suất được mô hình giải thích. "
               "Cột n là số phiên dùng để khớp mô hình, beta_se là sai số chuẩn của β và resid_std là độ lệch chuẩn phần dư.")
    c = st.columns(3)
    c[0].metric("Số phiên VNINDEX", s["vnindex_sessions"], border=True)
    c[1].metric("Trung vị β", f"{s['beta_median']:.3f}", border=True)
    c[2].metric("Trung vị R²", f"{s['r2_median']:.3f}", border=True)
    col1, col2 = st.columns(2)
    for col, var, t in ((col1, "beta", "β"), (col2, "r2", "R²")):
        with col:
            st.altair_chart(alt.Chart(m).mark_bar(color="#79ADD4").encode(
                x=alt.X(f"{var}:Q", bin=alt.Bin(maxbins=40), title=t),
                y=alt.Y("count():Q", title="Số mã")).properties(height=245, title=f"Phân phối {t} theo mã"))
    mm = m[m["symbol"].isin(ctx.keep())]
    st.caption("KPI và histogram dùng toàn mẫu. Bảng hệ số áp dụng bộ lọc sàn/ngân hàng.")
    if mm.empty:
        st.info("Không có hệ số mô hình cho bộ lọc hiện tại. Hãy mở rộng bộ lọc sàn hoặc ngành.")
    else:
        with st.expander("Bảng hệ số theo mã", expanded=True):
            st.dataframe(mm, hide_index=True, height=305, row_height=34,
                         column_order=["symbol", "n", "beta", "r2", "beta_se", "resid_std", "alpha", "board"],
                         column_config={"symbol": "Mã", "n": "Số phiên khớp",
                                        "beta": st.column_config.NumberColumn("β", format="%.4f"),
                                        "r2": st.column_config.NumberColumn("R²", format="%.4f"),
                                        "beta_se": st.column_config.NumberColumn("Sai số chuẩn β", format="%.4f"),
                                        "resid_std": st.column_config.NumberColumn("ĐLC phần dư", format="%.4f"),
                                        "alpha": st.column_config.NumberColumn("Hệ số chặn α", format="%.4f"),
                                        "board": "Sàn"})
    cite(ctx.src, "pc", rel, f"market_model/{p}_market_model_summary.json")


@guarded
def _corr_heatmap(ctx: Ctx, p: str, b: str):
    st.subheader(f"Heatmap tương quan — {reg.BRANCH_LABEL[b]}, {reg.PERIOD_LABEL[p]}")
    rel = f"correlation/{p}_{b}_pearson.csv"
    m = ctx.src.matrix("pc", rel)
    u = ctx.univ[ctx.univ["symbol"].isin(ctx.keep())].set_index("symbol")
    industry = st.selectbox("Ngành ICB trên heatmap", ["Tất cả", *sorted(u["icbName"].dropna().unique())],
                            key="hm_industry")
    if industry != "Tất cả":
        u = u[u["icbName"] == industry]
    mode_label = st.radio("Sắp xếp theo", ["Mã", "Sàn", "Ngành ICB", f"Cụm P1 (K = {ctx.k})"],
                          horizontal=True, key="hm_order")
    keep = [s for s in m.index if s in u.index]
    st.caption(f"{len(keep)}/{len(m)} mã · {reg.PERIOD_LABEL[p]} · {reg.BRANCH_LABEL[b]} · thang Pearson từ −1 đến +1.")
    if len(keep) < 2:
        st.warning("Cần ít nhất 2 mã để vẽ heatmap tương quan. Hãy mở rộng bộ lọc sàn hoặc ngành.")
        return
    selected_pair = _corr_pair_lookup(ctx, p, sorted(keep))
    if not L.upper_values(m.loc[keep, keep]).size:
        st.warning("Ma trận đã lưu thiếu hệ số tương quan giữa các mã sau lọc. Chưa đủ dữ liệu để vẽ heatmap.")
        return
    bounds = None
    if mode_label == "Mã":
        order = L.order_symbols(keep, "symbol")
    elif mode_label == "Sàn":
        bm = ctx.board_map()
        order = L.order_symbols(keep, "board", board=bm)
        bounds = _bounds([bm[s] for s in order])
    elif mode_label == "Ngành ICB":
        industry_map = u["icbName"].dropna().to_dict()
        order = sorted(keep, key=lambda s: (s not in industry_map, industry_map.get(s, ""), s))
        bounds = _bounds([industry_map.get(s) for s in order])
    else:
        lab = ctx.src.csv(f"p1:{b}_{p}", "reference/cluster_labels_k2_k10.csv",
                          required_columns=("symbol", f"k{ctx.k}"), dtype={"symbol": str})
        lm = dict(zip(lab["symbol"], lab[f"k{ctx.k}"]))
        order = L.order_symbols(keep, "cluster", labels=lm)
        bounds = _bounds([lm[s] for s in order])
        cite(ctx.src, f"p1:{b}_{p}", "reference/cluster_labels_k2_k10.csv")
    heatmap(m.loc[order, order], f"Pearson {reg.BRANCH_LABEL[b]} {reg.PERIOD_LABEL[p]} — {len(order)} mã",
            bounds=bounds, label="ρ Pearson", selected_pair=selected_pair)
    st.caption("Xanh: tương quan âm. Màu sáng: gần 0. Đỏ: tương quan dương. "
               "Hai đường đứt đánh dấu hàng và cột của cặp đã chọn.")
    cite(ctx.src, "pc", rel)


@guarded
def _corr_pair_lookup(ctx: Ctx, p: str, symbols: list[str]):
    st.markdown("**Tra cứu một cặp trên heatmap**")
    first, second = st.columns(2)
    with first:
        a = st.selectbox("Mã hàng", symbols, key="hm_pair_a")
    with second:
        b = st.selectbox("Mã cột", [symbol for symbol in symbols if symbol != a], key="hm_pair_b")
    pair = _corr_pairs(ctx, p, sorted([a, b])).reindex([tuple(sorted([a, b]))])
    values = pair.iloc[0]
    missing = values.index[values.isna()].tolist()
    if missing:
        st.warning(f"Cặp {a}–{b} thiếu hệ số đã lưu ở nhánh {', '.join(missing)}.")
    if not values.isna().all():
        st.dataframe(pair.assign(**{"Residual − Raw": pair["Residual"] - pair["Raw"]}).round(4))
    cite(ctx.src, "pc", *(f"correlation/{p}_{branch}_pearson.csv" for branch in reg.BRANCHES))
    return a, b


def _bounds(keys: list) -> list[int]:
    return [i for i in range(1, len(keys)) if keys[i] != keys[i - 1]]


@guarded
def _corr_symbol(ctx: Ctx, p: str):
    st.subheader("Tra cứu tương quan của một mã")
    syms = sorted(ctx.univ["symbol"])
    default = syms.index(ctx.symbol) if ctx.symbol in syms else syms.index("VCB") if "VCB" in syms else 0
    s = st.selectbox("Mã", syms, index=default, key="corr_sym")
    cols = {}
    for b in reg.BRANCHES:
        rel = f"correlation/{p}_{b}_pearson.csv"
        m = ctx.src.matrix("pc", rel)
        if s not in m.index:
            st.warning(f"Ma trận {reg.BRANCH_LABEL[b]} đã lưu cho {reg.PERIOD_LABEL[p]} thiếu mã {s} (`{rel}`).")
            return
        cols[f"ρ_{b}"] = m.loc[s]
    d = pd.DataFrame(cols).drop(index=s)
    d.index.name = "symbol"
    d = d.reset_index().merge(ctx.univ[["symbol", "board", "icbCode", "is_bank"]], on="symbol")
    d = d[d["symbol"].isin(ctx.keep())]
    cite(ctx.src, "pc", f"correlation/{p}_raw_pearson.csv", f"correlation/{p}_resid_pearson.csv")
    if d.empty:
        st.info(f"Tổ hợp bộ lọc hiện tại không còn mã nào khác để đối chiếu tương quan với {s}. "
                "Hãy mở rộng bộ lọc sàn hoặc ngành, hoặc chọn mã tra cứu khác.")
        return
    b = ctx.branch
    ranked = d.dropna(subset=[f"ρ_{b}"])
    paired = d.dropna(subset=["ρ_raw", "ρ_resid"])
    if len(paired) < len(d):
        st.warning("Một số mã thiếu hệ số tương quan trong dữ liệu đã lưu. Các ô thiếu trong bảng được giữ nguyên.")
    if ranked.empty:
        st.warning(f"Không có hệ số tương quan {reg.BRANCH_LABEL[b]} để xếp hạng các mã sau lọc.")
    else:
        n = st.slider("Số mã hiển thị mỗi phía", 5, 30, 15, key="corr_n")
        top = pd.concat([ranked.nlargest(n, f"ρ_{b}").assign(phía="cao nhất"),
                         ranked.nsmallest(n, f"ρ_{b}").assign(phía="thấp nhất")])
        st.altair_chart(alt.Chart(top).mark_bar().encode(
            x=alt.X(f"ρ_{b}:Q", title=f"ρ với {s} ({reg.BRANCH_LABEL[b]})"), y=alt.Y("symbol:N", sort="-x", title=None),
            color=alt.value("#174A7E" if b == "raw" else "#79ADD4"),
            opacity=alt.Opacity("phía:N", title="Xếp hạng", scale=alt.Scale(range=[0.95, 0.45])),
            tooltip=["symbol", "board", "phía", "ρ_raw", "ρ_resid"]
        ).properties(height=max(300, 14 * len(top))))
    if paired.empty:
        st.warning("Không có mã có đủ cả hai hệ số để vẽ biểu đồ so sánh Raw và Residual.")
    else:
        scale = alt.Scale(domain=[-1, 1])
        points = alt.Chart(paired.assign(mã_tra_cứu=s)).mark_circle(size=55, opacity=0.72, color="#174A7E").encode(
            x=alt.X("ρ_raw:Q", title="Tương quan Raw (ρ)", scale=scale),
            y=alt.Y("ρ_resid:Q", title="Tương quan Residual (ρ)", scale=scale),
            tooltip=[alt.Tooltip("mã_tra_cứu:N", title="Mã tra cứu"), alt.Tooltip("symbol:N", title="Mã đối chiếu"),
                     "board", alt.Tooltip("ρ_raw:Q", format=".4f"), alt.Tooltip("ρ_resid:Q", format=".4f")])
        diagonal = alt.Chart(pd.DataFrame({"bound": [-1, 1]})).mark_line(color="#64748B", strokeDash=[5, 4]).encode(
            x=alt.X("bound:Q", scale=scale), y=alt.Y("bound:Q", scale=scale))
        st.altair_chart((diagonal + points).properties(height=470, title=f"{s} · Raw và Residual theo mã đối chiếu"))
        st.caption("Đường đứt y = x là mức giữ nguyên. Điểm dưới đường có hệ số Residual thấp hơn Raw.")
    st.dataframe(d.sort_values(f"ρ_{b}", ascending=False), hide_index=True, height=300)


# ============================================================================ 4. Bear vs Normal
_PERIOD_COLORS = ["#174A7E", "#79ADD4"]
_PERIOD_STATS = {
    "mean": "Trung bình", "median": "Trung vị", "std": "Độ lệch chuẩn",
    "q25": "P25", "q75": "P75", "share_positive": "Tỷ lệ ρ dương",
    "share_abs_ge_0.5": "Tỷ lệ |ρ| ≥ 0,5", "share_ge_0.5": "Tỷ lệ ρ ≥ 0,5",
}


def page_periods(ctx: Ctx):
    st.title("So sánh Bear 2022 và Normal 2024")
    st.caption(f"Nhánh đang xem: {reg.BRANCH_LABEL[ctx.branch]}. Hai cửa sổ có lịch và số phiên khác nhau. "
               "So sánh mô tả trên mẫu nghiên cứu, không suy ra nguyên nhân.")
    overall, ci, groups, pairs = st.tabs(["Toàn mẫu", "Bootstrap", "Theo sàn", "Theo từng cặp"])
    with overall:
        _period_tables(ctx)
    with ci:
        _period_bootstrap(ctx)
    with groups:
        _period_exchanges(ctx)
    with pairs:
        _period_scatter(ctx, ctx.branch)


@guarded
def _period_tables(ctx: Ctx):
    rel = "correlation/summary_raw_vs_resid.csv"
    cols = ["mean", "median", "std", "q25", "q75", "share_positive", "share_abs_ge_0.5"]
    s = ctx.src.csv("pc", rel, required_columns=["method", "data", "period", *cols])
    s = s[s["method"] == "pearson"].set_index(["data", "period"])
    rel_b, rel_n = (f"correlation/{p}_{ctx.branch}_pearson.csv" for p in reg.PERIODS)
    mb, mn = ctx.src.matrix("pc", rel_b), ctx.src.matrix("pc", rel_n)
    keep = mb.index.intersection(mn.index)
    xb, xn, valid = _period_pair_values(mb, mn, keep.tolist())
    st.subheader("Tương quan Pearson trên mẫu nghiên cứu")
    st.caption("KPI và bảng dùng mẫu chính, không áp dụng lọc sàn/ngân hàng. Lọc mã chỉ áp dụng cho mục Theo từng cặp.")
    if valid.any():
        mean_b, mean_n = xb[valid].mean(), xn[valid].mean()
        diff = mean_b - mean_n
        cards = st.columns(5)
        for cell, label, value in zip(cards, ["Số mã chung", "Cặp hợp lệ chung", "Mean Bear 2022", "Mean Normal 2024",
                                             "Δ Mean · Bear − Normal"],
                                      [str(len(keep)), f"{valid.sum():,}".replace(",", "."), f"{mean_b:.4f}",
                                       f"{mean_n:.4f}", f"{diff:+.4f}"]):
            cell.metric(label, value, border=True)
        direction = "cao hơn" if diff > 0 else "thấp hơn" if diff < 0 else "bằng"
        st.markdown(f"Trên cùng tập cặp hợp lệ, tương quan trung bình Bear 2022 **{direction}** Normal 2024.")
    else:
        st.warning("Không đủ cặp chung để hiển thị KPI.")
    cite(ctx.src, "pc", rel_b, rel_n)
    for branch in (ctx.branch, next(b for b in reg.BRANCHES if b != ctx.branch)):
        with st.expander(f"Thống kê Pearson · {reg.BRANCH_LABEL[branch]}", expanded=branch == ctx.branch):
            if branch not in s.index.get_level_values("data"):
                st.warning("Thiếu thống kê Pearson đã lưu cho nhánh này.")
                continue
            t = s.loc[branch, cols].reindex(reg.PERIODS).T
            t.index = [_PERIOD_STATS[name] for name in t.index]
            t.columns = [reg.PERIOD_LABEL[p] for p in t.columns]
            t["Δ Bear − Normal"] = t["Bear 2022"] - t["Normal 2024"]
            st.dataframe(t, row_height=34, column_config={
                name: st.column_config.NumberColumn(format="%+.4f" if name.startswith("Δ") else "%.4f")
                for name in t.columns
            })
            st.caption("Tỷ lệ hiển thị theo thang 0–1. Δ lấy giá trị Bear trừ Normal.")
            if t.loc[["Trung vị", "Độ lệch chuẩn"]].notna().all().all():
                med, spread = t.loc["Trung vị"], t.loc["Độ lệch chuẩn"]
                st.caption(f"Trung vị Bear → Normal: {med.iloc[0]:.4f} → {med.iloc[1]:.4f}. "
                           f"Độ lệch chuẩn: {spread.iloc[0]:.4f} → {spread.iloc[1]:.4f}.")
            cite(ctx.src, "pc", rel)
    with st.expander("Độ tương đồng thứ hạng cặp giữa hai kỳ"):
        st.dataframe(ctx.src.csv("pc", "correlation/period_stability_raw_vs_resid.csv"), hide_index=True,
                     column_config={"data": "Nhánh", "spearman_bear_vs_normal_pairs":
                                    st.column_config.NumberColumn("Spearman giữa hai kỳ", format="%.4f"),
                                    "mae": st.column_config.NumberColumn("Sai lệch tuyệt đối TB", format="%.4f")})
        cite(ctx.src, "pc", "correlation/period_stability_raw_vs_resid.csv")


@guarded
def _period_bootstrap(ctx: Ctx):
    st.subheader("Chênh lệch Bear − Normal và khoảng tin cậy 95%")
    rel = "bootstrap/summary_diff_bear_minus_normal.csv"
    point = "point_bear_minus_normal"
    d = ctx.src.csv("pc", rel, required_columns=("data", "stat", point, "ci_low", "ci_high", "ci_excludes_0"))
    cite(ctx.src, "pc", rel, "bootstrap/summary_ci.csv")
    st.caption("CI percentile 95% từ bootstrap khối ngày không vòng trên mẫu chính toàn kỳ. "
               "Chấm là ước lượng, đoạn ngang là CI, đường đứt tại 0 là mốc không chênh lệch.")
    metadata = ctx.src.csv("pc", "bootstrap/summary_ci.csv", required_columns=("B", "L"))[["B", "L"]].dropna().drop_duplicates()
    if len(metadata) == 1:
        row = metadata.iloc[0]
        st.caption(f"B = {row['B']:g} lần lấy mẫu lại · L = {row['L']:g} phiên mỗi khối.")
    if d.empty:
        st.warning("Không có kết quả chênh lệch Bootstrap đã lưu.")
        return
    d = d.assign(Nhánh=d["data"].map(reg.BRANCH_LABEL), Chỉ_tiêu=d["stat"].map(_PERIOD_STATS))
    complete = d[[point, "ci_low", "ci_high"]].notna().all(axis=1)
    d["CI so với 0"] = d["ci_excludes_0"].map({True: "Không chứa 0", False: "Có chứa 0"})
    d.loc[~complete, "CI so với 0"] = "Thiếu ước lượng hoặc cận"
    with st.expander("Bảng ước lượng và cận tin cậy", expanded=True):
        st.dataframe(d, hide_index=True, row_height=34,
                     column_order=["Nhánh", "Chỉ_tiêu", point, "ci_low", "ci_high", "CI so với 0"],
                     column_config={"Chỉ_tiêu": "Chỉ tiêu", point: st.column_config.NumberColumn("Ước lượng", format="%+.4f"),
                                    "ci_low": st.column_config.NumberColumn("Cận dưới 95%", format="%+.4f"),
                                    "ci_high": st.column_config.NumberColumn("Cận trên 95%", format="%+.4f")})
    if not complete.all():
        st.warning(f"{(~complete).sum()} dòng thiếu ước lượng hoặc cận CI. Các dòng này chỉ xuất hiện trong bảng.")
    if not complete.any():
        return
    valid = d.loc[complete]
    palette = alt.Scale(domain=["Raw", "Residual"], range=_PERIOD_COLORS)
    base = alt.Chart(valid).encode(y=alt.Y("Chỉ_tiêu:N", title=None), yOffset="Nhánh:N",
                                   color=alt.Color("Nhánh:N", scale=palette, legend=alt.Legend(orient="top")),
                                   tooltip=["Nhánh", "Chỉ_tiêu", *[alt.Tooltip(f"{c}:Q", format=".4f")
                                                                   for c in (point, "ci_low", "ci_high")], "CI so với 0"])
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(strokeDash=[5, 4], color="#64748B").encode(x="x:Q")
    st.altair_chart((zero + base.mark_rule(strokeWidth=3).encode(
        x=alt.X("ci_low:Q", title="Bear − Normal (ρ hoặc tỷ lệ 0–1)"), x2="ci_high:Q")
        + base.mark_point(filled=True, size=105).encode(x=f"{point}:Q")).properties(height=290))
    mean = valid[(valid["data"] == ctx.branch) & (valid["stat"] == "mean")]
    if not mean.empty:
        row = mean.iloc[0]
        st.markdown(f"**Mean · {row['Nhánh']}: {row[point]:+.4f}**. "
                    f"CI 95% [{row['ci_low']:+.4f}, {row['ci_high']:+.4f}] · {row['CI so với 0']}.")
    st.caption("CI mô tả độ bất định khi lấy mẫu lại theo khối. Trạng thái chứa 0 lấy từ kết quả đã lưu.")


@guarded
def _period_exchanges(ctx: Ctx):
    st.subheader("Tương quan theo cặp nhóm sàn")
    frames = []
    for p in reg.PERIODS:
        for b in reg.BRANCHES:
            x = ctx.src.csv("pc", f"correlation/{p}_{b}_by_exchange_group.csv")
            x["cửa_sổ"] = reg.PERIOD_LABEL[p]; x["nhánh"] = reg.BRANCH_LABEL[b]
            frames.append(x)
    x = pd.concat(frames)
    st.caption("HOSE, HNX và UPCOM theo snapshot universe. Các giá trị dùng nhóm cặp trên mẫu chính toàn kỳ.")
    valid = x.dropna(subset=["mean"])
    if valid.empty:
        st.warning("Các nhóm sàn không có trung bình tương quan để vẽ.")
        return
    scale = alt.Scale(domain=list(reg.PERIOD_LABEL.values()), range=_PERIOD_COLORS)
    domain = [min(0, valid["mean"].min()), max(0, valid["mean"].max())]
    for branch in (ctx.branch, next(b for b in reg.BRANCHES if b != ctx.branch)):
        label = reg.BRANCH_LABEL[branch]
        frame = valid[valid["nhánh"] == label]
        if frame.empty:
            st.warning(f"Thiếu trung bình theo nhóm sàn cho nhánh {label}.")
            continue
        with st.expander(f"Cặp sàn · {label}", expanded=branch == ctx.branch):
            st.altair_chart(alt.Chart(frame).mark_bar().encode(
                y=alt.Y("group:N", title="Cặp sàn"), yOffset="cửa_sổ:N",
                x=alt.X("mean:Q", title="ρ trung bình", scale=alt.Scale(domain=domain)),
                color=alt.Color("cửa_sổ:N", title=None, scale=scale, legend=alt.Legend(orient="top")),
                tooltip=["cửa_sổ", "group", alt.Tooltip("mean:Q", format=".4f"), "count"]
            ).properties(height=320))
            means = frame.pivot(index="group", columns="cửa_sổ", values="mean").reindex(columns=scale.domain).dropna()
            if not means.empty:
                change = means.iloc[:, 0] - means.iloc[:, 1]
                largest = change.abs().idxmax()
                st.caption(f"{largest} có độ lớn chênh lệch trung bình lớn nhất giữa các nhóm có dữ liệu hai kỳ "
                           f"(Bear − Normal: {change.loc[largest]:+.4f}).")
    st.caption("Nguồn: run `" + ctx.src.runs["pc"]["dir"] + "` — `correlation/{kỳ}_{nhánh}_by_exchange_group.csv`")


def _period_pair_values(mb: pd.DataFrame, mn: pd.DataFrame, keep: list[str]):
    i, j = np.triu_indices(len(keep), k=1)
    xb = mb.loc[keep, keep].to_numpy()[i, j]
    xn = mn.loc[keep, keep].to_numpy()[i, j]
    return xb, xn, np.isfinite(xb) & np.isfinite(xn)


@guarded
def _period_scatter(ctx: Ctx, b: str):
    st.subheader(f"Tương quan từng cặp: Bear 2022 so với Normal 2024 ({reg.BRANCH_LABEL[b]})")
    mb = ctx.src.matrix("pc", f"correlation/bear_2022_{b}_pearson.csv")
    mn = ctx.src.matrix("pc", f"correlation/normal_2024_{b}_pearson.csv")
    keep = [s for s in mb.index if s in set(ctx.keep()) and s in mn.index]
    if len(keep) < 2:
        st.warning("Cần ít nhất 2 mã chung giữa hai kỳ để vẽ biểu đồ. Hãy mở rộng bộ lọc sàn hoặc ngành.")
        return
    xb, xn, valid = _period_pair_values(mb, mn, keep)
    if not valid.any():
        st.warning("Không có cặp mã có đủ hệ số tương quan ở cả hai kỳ để vẽ biểu đồ.")
        return
    if not valid.all():
        st.warning("Biểu đồ chỉ dùng các cặp mã có hệ số tương quan ở cả hai kỳ.")
    xb, xn = xb[valid], xn[valid]
    st.caption(f"{len(xb):,} cặp hợp lệ chung · {len(keep)} mã sau lọc sàn/ngân hàng.".replace(",", "."))
    st.markdown("**Trên đường y = x**: Normal cao hơn Bear. **Dưới đường**: Bear cao hơn Normal. "
                "Điểm càng xa đường thì chênh lệch càng lớn.")
    st.caption(f"{(xn > xb).mean():.1%} cặp có hệ số cao hơn ở Normal và {(xn < xb).mean():.1%} thấp hơn. "
               "Hai hệ số gần nhau cho thấy ít thay đổi giữa hai cửa sổ đang so sánh.")
    with st.expander("Tra cứu và đánh dấu một cặp"):
        syms = sorted(keep)
        left, right = st.columns(2)
        with left:
            a = st.selectbox("Mã thứ nhất", syms, index=syms.index(ctx.symbol) if ctx.symbol in syms else 0,
                             key="period_pair_a")
        with right:
            c = st.selectbox("Mã thứ hai", [symbol for symbol in syms if symbol != a], key="period_pair_b")
        rb, rn = mb.at[a, c], mn.at[a, c]
        if np.isfinite(rb) and np.isfinite(rn):
            st.markdown(f"**{a}–{c}** · Bear **{rb:.4f}** · Normal **{rn:.4f}** · Bear − Normal **{rb-rn:+.4f}**")
        else:
            st.warning(f"Cặp {a}–{c} thiếu hệ số ở ít nhất một kỳ.")
    fig, ax = plt.subplots(figsize=(9, 7.5))
    h = ax.hist2d(xb, xn, bins=80, range=[[-1, 1], [-1, 1]], cmap="Blues", cmin=1, norm="log")
    ax.plot([-1, 1], [-1, 1], color="#475569", lw=1.1, ls="--", label="y = x")
    if np.isfinite(rb) and np.isfinite(rn):
        ax.scatter(rb, rn, s=92, facecolors="none", edgecolors="#C2410C", linewidths=1.8, label=f"{a}–{c}")
    ax.set_aspect("equal", adjustable="box")
    ax.set(xlim=(-1, 1), ylim=(-1, 1), xlabel="Pearson ρ · Bear 2022", ylabel="Pearson ρ · Normal 2024")
    ax.legend(loc="upper left")
    fig.colorbar(h[3], ax=ax, label="Số cặp mỗi ô (thang log)")
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
    cite(ctx.src, "pc", f"correlation/bear_2022_{b}_pearson.csv", f"correlation/normal_2024_{b}_pearson.csv")


# ============================================================================ 5. P1
def _finite_rows(frame: pd.DataFrame, *columns: str) -> pd.DataFrame:
    return frame.loc[np.isfinite(frame[list(columns)].to_numpy(dtype=float, na_value=np.nan)).all(axis=1)]


def _extreme_labels(frame: pd.DataFrame, value: str, label: str, *, largest: bool) -> tuple[str, float]:
    """Call with a nonempty frame of finite values. Keep all exact ties."""
    target = frame[value].max() if largest else frame[value].min()
    labels = ", ".join(frame.loc[frame[value].eq(target), label].astype(str))
    return labels, target


def page_p1(ctx: Ctx):
    st.title("Phân cụm P1 (K = 2–10)")
    st.markdown(f"Case: **{reg.case_label(ctx.case)}**, K đang chọn: **{ctx.k}**. Phương pháp: average linkage trên "
                "d = √(2(1−ρ)), `cut_tree`, nhãn cụm đánh số theo cỡ giảm dần.")
    _p1_validation(ctx)
    _p1_silhouette(ctx)
    _p1_clusters(ctx)
    _p1_dendrogram(ctx)


@guarded
def _p1_validation(ctx: Ctx):
    rk = f"p1:{ctx.case}"
    v = ctx.src.json(rk, "diagnostics/input_validation.json")
    c = st.columns(4)
    c[0].metric("Số mã", v["n"])
    c[1].metric("Vi phạm bất đẳng thức tam giác", v["triangle_violations"])
    c[2].metric("ρ nhỏ nhất", f"{v['pearson_min_offdiag']:.3f}")
    c[3].metric("ρ lớn nhất", f"{v['pearson_max_offdiag']:.3f}")
    cite(ctx.src, rk, "diagnostics/input_validation.json")


@guarded
def _p1_silhouette(ctx: Ctx):
    rk = f"p1:{ctx.case}"
    s = ctx.src.csv(rk, "diagnostics/silhouette_by_k.csv")
    st.subheader("Silhouette trung bình và trung vị theo K")
    long = s.melt(id_vars="k", value_vars=["silhouette_mean", "silhouette_median"], var_name="chỉ_số",
                  value_name="giá_trị")
    line = alt.Chart(long).mark_line(point=True).encode(x=alt.X("k:O", title="K"), y=alt.Y("giá_trị:Q", title="Silhouette"),
                                                        color="chỉ_số:N", tooltip=["k", "chỉ_số", "giá_trị"])
    rule = alt.Chart(pd.DataFrame({"k": [ctx.k]})).mark_rule(color="red", strokeDash=[4, 3]).encode(x="k:O")
    st.altair_chart((line + rule).properties(height=240))
    st.dataframe(s, hide_index=True)
    st.caption("Silhouette so sánh mức gần cụm của chính mã với cụm lân cận gần nhất. Vạch đánh dấu K đang chọn.")
    current = _finite_rows(s[s["k"].eq(ctx.k)], "silhouette_mean", "silhouette_median")
    if len(current) == 1:
        row = current.iloc[0]
        st.caption(f"Toàn mẫu, K = {ctx.k}: trung bình {row.silhouette_mean:.4f}, trung vị {row.silhouette_median:.4f}. "
                   "Việc chọn K cần thêm tiêu chí ngoài Silhouette.")
    else:
        st.info(f"Chưa đủ số liệu Silhouette tại K = {ctx.k}.")
    cite(ctx.src, rk, "diagnostics/silhouette_by_k.csv")


@guarded
def _p1_clusters(ctx: Ctx):
    rk = f"p1:{ctx.case}"
    k = ctx.k
    sizes = ctx.src.csv(rk, "diagnostics/cluster_sizes_by_k.csv")
    sizes = sizes[sizes["k"] == k]
    st.subheader(f"Các cụm tại K = {k}")
    st.altair_chart(alt.Chart(sizes).mark_bar().encode(
        x=alt.X("cluster:O", title="Cụm"), y=alt.Y("size:Q", title="Số mã"),
        tooltip=["cluster", "size", "share", "silhouette_mean", "n_negative_silhouette"]).properties(height=220))
    st.dataframe(sizes.drop(columns=["members_preview"]), hide_index=True)
    valid_sizes = _finite_rows(sizes, "size")
    st.caption("Chiều cao cột là số mã của cụm P1 trên toàn mẫu.")
    if not valid_sizes.empty:
        big, hi = _extreme_labels(valid_sizes, "size", "cluster", largest=True)
        small, lo = _extreme_labels(valid_sizes, "size", "cluster", largest=False)
        st.caption(f"K = {k}: cụm lớn nhất {big} ({hi:g} mã), nhỏ nhất {small} ({lo:g} mã).")
    else:
        st.info("Chưa đủ số liệu kích thước cụm.")
    cite(ctx.src, rk, "diagnostics/cluster_sizes_by_k.csv")

    ex = ctx.src.csv(rk, "diagnostics/cluster_by_exchange.csv")
    ex = ex[ex["k"] == k]
    st.altair_chart(alt.Chart(ex).mark_bar().encode(
        x=alt.X("cluster:O", title="Cụm"), y=alt.Y("count:Q", title="Số mã"), color=alt.Color("exchange:N", title="Sàn"),
        tooltip=["cluster", "exchange", "count", "share_within_cluster", "share_of_exchange"]).properties(height=220))
    st.caption("Tỷ lệ trong cụm lấy tổng số mã của cụm làm mẫu số. Tỷ lệ trong sàn lấy tổng số mã của sàn "
               "trong mẫu nghiên cứu làm mẫu số. Biểu đồ dùng toàn mẫu.")
    valid_exchange = _finite_rows(ex, "count", "share_within_cluster")
    total_by_cluster = ex.groupby("cluster")["count"].sum(min_count=1)
    leaders = []
    for cluster, rows in valid_exchange.groupby("cluster"):
        original = ex[ex["cluster"].eq(cluster)]
        total = total_by_cluster.loc[cluster]
        if len(rows) != len(original) or total <= 0:
            continue
        boards, share = _extreme_labels(rows, "share_within_cluster", "exchange", largest=True)
        count = rows.loc[rows["share_within_cluster"].eq(share), "count"].iloc[0]
        leaders.append(f"Cụm {cluster}: {boards} ({count:g}/{total:g} mã mỗi sàn đứng đầu, {share:.1%}).")
    if leaders:
        with st.expander("Sàn có tỷ lệ lớn nhất trong từng cụm"):
            st.markdown("\n".join(f"- {item}" for item in leaders))
    if valid_exchange.empty or len(leaders) < ex["cluster"].nunique():
        st.info("Một số cụm chưa đủ dữ liệu để xác định sàn có tỷ lệ lớn nhất.")
    cite(ctx.src, rk, "diagnostics/cluster_by_exchange.csv")

    lab = ctx.src.csv(rk, "reference/cluster_labels_k2_k10.csv", dtype={"symbol": str})
    lab = lab.merge(ctx.univ[["symbol", "icbCode", "is_bank", "is_core12"]], on="symbol", how="left")
    core = lab[lab["is_core12"]]
    cc = core[f"k{k}"].value_counts().sort_index()
    st.markdown("**Vị trí 12 ngân hàng lõi tại K = %d:** " % k +
                "; ".join(f"cụm {c}: {n} mã" for c, n in cc.items()))
    if ctx.symbol:
        row = lab[lab["symbol"] == ctx.symbol]
        if len(row):
            path = pd.DataFrame([{f"K={x}": int(row[f"k{x}"].iloc[0]) for x in reg.K_RANGE}])
            st.markdown(f"**Cụm của {ctx.symbol} qua các K**")
            st.dataframe(path, hide_index=True)
        else:
            st.warning(f"Run P1 của case này thiếu nhãn cụm đã lưu cho mã {ctx.symbol}.")
    st.markdown("**Thành viên theo cụm** (áp dụng bộ lọc sàn / ngân hàng)")
    view = lab[lab["symbol"].isin(ctx.keep())][["symbol", "board", "icbCode", "is_bank", "is_core12", f"k{k}"]]
    cl = st.selectbox("Cụm", ["Tất cả"] + sorted(view[f"k{k}"].unique().tolist()), key="p1_cluster")
    if cl != "Tất cả":
        view = view[view[f"k{k}"] == cl]
    if view.empty:
        st.info("Không có thành viên cụm phù hợp. Hãy đổi cụm hoặc mở rộng bộ lọc sàn hoặc ngành.")
    else:
        st.dataframe(view.sort_values([f"k{k}", "symbol"]), hide_index=True, height=300)
        selection = "mọi cụm" if cl == "Tất cả" else f"cụm {cl}"
        st.caption(f"K = {k} · {selection}: {len(view)} thành viên sau lọc sàn/ngân hàng.")
    cite(ctx.src, rk, "reference/cluster_labels_k2_k10.csv")


@guarded
def _p1_dendrogram(ctx: Ctx):
    rk = f"p1:{ctx.case}"
    rel = f"figures/dendrogram_{ctx.case}_average.png"
    with st.expander("Dendrogram (ảnh đã lưu của run P1)"):
        st.image(ctx.src.run_bytes(rk, rel))
        st.caption("Hai nhánh gặp nhau tại độ cao gộp theo khoảng cách của cây average linkage. "
                   "Ảnh tĩnh theo Case, giữ nguyên khi đổi K.")
        cite(ctx.src, rk, rel)


# ============================================================================ 6. P2-A
def _local_k(ctx: Ctx, allowed: tuple[int, ...], key: str) -> int:
    if ctx.k not in allowed:
        st.info(f"Output này chỉ có K ∈ {set(allowed)}; K = {ctx.k} ở thanh bên không có dữ liệu. Chọn K bên dưới.")
    default = ctx.k if ctx.k in allowed else reg.PRIMARY_K
    return st.radio("K", allowed, index=allowed.index(default), horizontal=True, key=key)


def page_p2a(ctx: Ctx):
    st.title("Độ ổn định phân cụm P2-A (Bootstrap khối)")
    st.markdown(f"Case: **{reg.case_label(ctx.case)}**. B = 300 replicate, khối L = 6 phiên, seed 20261128; so sánh mỗi "
                "replicate với phân cụm P1 của chính case.")
    k = _local_k(ctx, reg.P2A_KS, "p2a_k")
    tab1, tab2 = st.tabs(["A. Độ ổn định toàn bộ phân cụm", "B. Độ ổn định nhóm 12 ngân hàng lõi"])
    with tab1:
        st.caption("Đo mức lặp lại của **toàn bộ phân hoạch** và từng cụm P1 qua các replicate.")
        _p2a_overall(ctx, k)
    with tab2:
        st.caption("Đo riêng **12 ngân hàng lõi** (ACB, BID, CTG, MBB, MSB, OCB, SHB, STB, TCB, TPB, VIB, VPB) và cụm P1 "
                   "chứa chúng. Đây là câu hỏi khác với độ ổn định toàn bộ phân cụm.")
        _p2a_bank(ctx, k)


@guarded
def _p2a_overall(ctx: Ctx, k: int):
    rk = f"p2a:{ctx.case}"
    a = ctx.src.csv(rk, "stability/ari_summary.csv")
    st.subheader("ARI giữa replicate và P1")
    if not a["n_valid"].gt(0).any():
        st.warning("Không có replicate hợp lệ trong kết quả đã lưu để hiển thị chỉ số ổn định.")
        cite(ctx.src, rk, "stability/ari_summary.csv")
        return
    base = alt.Chart(a).encode(x=alt.X("K:O"))
    # Vega-Lite treats unescaped dots in field names as nested paths.
    tooltip = [
        alt.Tooltip(field=name.replace(".", r"\."), type="quantitative", title=name)
        for name in a.columns
    ]
    st.altair_chart((base.mark_rule().encode(
        y=alt.Y(field=r"q0\.025", type="quantitative", title="ARI"), y2=alt.Y2(field=r"q0\.975"))
        + base.mark_bar(size=18, opacity=0.4).encode(
            y=alt.Y(field=r"q0\.25", type="quantitative"), y2=alt.Y2(field=r"q0\.75"))
        + base.mark_point(filled=True, color="black").encode(y="median:Q", tooltip=tooltip)
    ).properties(height=240))
    st.dataframe(a, hide_index=True)
    st.caption("ARI đo độ tương đồng toàn phân hoạch giữa replicate và P1, có hiệu chỉnh theo ngẫu nhiên. "
               "Vạch là P2,5–P97,5, khối là P25–P75 và điểm là trung vị. Biểu đồ giữ toàn bộ dãy K đã lưu.")
    selected = _finite_rows(a[a["K"].eq(k) & a["n_valid"].gt(0)], "median", "q0.25", "q0.75", "n_valid")
    if len(selected) == 1:
        row = selected.iloc[0]
        st.caption(f"K cục bộ = {k}: ARI trung vị {row['median']:.4f}, "
                   f"P25–P75 [{row['q0.25']:.4f}, {row['q0.75']:.4f}], {row['n_valid']:g} replicate hợp lệ.")
    else:
        st.info(f"Chưa đủ thống kê ARI tại K = {k}.")
    cite(ctx.src, rk, "stability/ari_summary.csv")

    st.subheader(f"Jaccard từng cụm P1 tại K = {k}")
    j = ctx.src.csv(rk, f"stability/jaccard_by_cluster_k{k}.csv")
    st.altair_chart(alt.Chart(j).mark_bar().encode(
        x=alt.X("cluster:O", title="Cụm P1"), y=alt.Y("jbar_cond:Q", title="Jaccard trung bình", scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("final:N", title="Phân loại"), tooltip=["cluster", "size", "jbar_cond", "jaccard_median", "final"]
    ).properties(height=240))
    st.dataframe(j.drop(columns=["members", "jbar_cond_exact"]), hide_index=True)
    with st.expander("Thành viên từng cụm"):
        st.dataframe(j[["cluster", "size", "members"]], hide_index=True)
    st.caption("Phân loại ở cột `final` do pipeline P2-A gán theo ngưỡng chốt trước; Dashboard không phân loại lại.")
    st.caption("Mỗi cột là Jaccard trung bình giữa cụm P1 và cụm khớp nhất trong từng replicate hợp lệ. "
               "Jaccard lấy số thành viên chung chia cho tổng số thành viên khác nhau trong hai cụm.")
    valid_j = _finite_rows(j, "jbar_cond")
    if valid_j.empty:
        st.info("Chưa đủ Jaccard trung bình để đối chiếu các cụm.")
    else:
        high, hi = _extreme_labels(valid_j, "jbar_cond", "cluster", largest=True)
        low, lo = _extreme_labels(valid_j, "jbar_cond", "cluster", largest=False)
        st.caption(f"K = {k}, {len(valid_j)}/{len(j)} cụm có số liệu: Jaccard trung bình cao nhất "
                   f"{hi:.4f} (cụm {high}), thấp nhất {lo:.4f} (cụm {low}).")
    cite(ctx.src, rk, f"stability/jaccard_by_cluster_k{k}.csv")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Phân bố cỡ cụm trong replicate**")
        sizes = ctx.src.csv(rk, f"stability/size_distribution_k{k}.csv")
        st.dataframe(sizes, hide_index=True)
        valid_sizes = _finite_rows(sizes, "q0.5", "q0.25", "q0.75").set_index("statistic")
        for stat, label, fmt in (("largest_share", "Tỷ phần mẫu trong cụm lớn nhất", ".1%"),
                                 ("n_singletons", "Số cụm một mã", ".1f")):
            if stat in valid_sizes.index:
                row = valid_sizes.loc[stat]
                st.caption(f"{label}: trung vị {row['q0.5']:{fmt}}, "
                           f"P25–P75 [{row['q0.25']:{fmt}}, {row['q0.75']:{fmt}}].")
            else:
                st.info(f"Chưa đủ phân vị đã lưu cho chỉ tiêu {label.lower()}.")
        cite(ctx.src, rk, f"stability/size_distribution_k{k}.csv")
    with c2:
        st.markdown("**Vi phạm bất đẳng thức tam giác (mô tả)**")
        st.dataframe(ctx.src.csv(rk, "stability/triangle_summary.csv"), hide_index=True)
        cite(ctx.src, rk, "stability/triangle_summary.csv")

    st.subheader(f"Độ ổn định từng mã tại K = {k}")
    s = ctx.src.csv(rk, f"stability/stock_stability_k{k}.csv", dtype={"symbol": str})
    s = s.merge(ctx.univ[["symbol", "board", "is_bank", "is_core12"]], on="symbol")
    sv = s[s["symbol"].isin(ctx.keep())]
    points = _finite_rows(sv, "within_stability", "separation")
    st.caption("Trục X là xác suất đồng cụm trung bình với các mã khác trong cụm P1. Trục Y là xác suất đồng cụm "
               "trung bình với mã ngoài cụm P1. Trục X thiếu ở cụm chỉ có một mã.")
    excluded = len(sv) - len(points)
    if points.empty:
        st.info(f"Chưa đủ điểm có cả hai tọa độ sau lọc. Số mã bị loại do thiếu tọa độ hữu hạn: {excluded}.")
    else:
        st.altair_chart(alt.Chart(points).mark_circle(size=40, opacity=0.6).encode(
            x=alt.X("within_stability:Q", title="Đồng cụm với mã trong cụm P1"),
            y=alt.Y("separation:Q", title="Đồng cụm với mã ngoài cụm P1"),
            color=alt.Color("ref_cluster:N", title="Cụm P1"), tooltip=["symbol", "board", "ref_cluster",
                                                                      "within_stability", "separation"]
        ).properties(height=300))
        st.caption(f"K = {k}: {len(points)} điểm sau lọc, {excluded} mã thiếu tọa độ hữu hạn. "
                   f"Trung vị xác suất với mã cùng cụm {points['within_stability'].median():.4f}, "
                   f"với mã ngoài cụm {points['separation'].median():.4f}.")
    if ctx.symbol:
        st.dataframe(s[s["symbol"] == ctx.symbol], hide_index=True)
    if not sv.empty:
        st.dataframe(sv.sort_values("within_stability"), hide_index=True, height=260)
    cite(ctx.src, rk, f"stability/stock_stability_k{k}.csv")

    with st.expander(f"Heatmap co-association tại K = {k} (tỷ lệ replicate hai mã cùng cụm)"):
        m = ctx.src.matrix(rk, f"stability/coassociation_k{k}.csv")
        keep = [x for x in m.index if x in set(ctx.keep())]
        finite_pairs = L.upper_values(m.loc[keep, keep])
        st.caption("Mỗi ô ngoài đường chéo là tỷ lệ replicate hợp lệ xếp hai mã cùng cụm.")
        if finite_pairs.size:
            lm = dict(zip(s["symbol"], s["ref_cluster"]))
            order = L.order_symbols(keep, "cluster", labels=lm)
            heatmap(m.loc[order, order], f"Co-association K = {k} — sắp theo cụm P1", vmin=0, vmax=1, cmap="viridis",
                    bounds=_bounds([lm[x] for x in order]), label="tỷ lệ")
            st.caption(f"{len(order)} mã sau lọc, {finite_pairs.size} cặp hữu hạn ngoài đường chéo.")
        elif len(keep) >= 2:
            st.warning("Chưa đủ hệ số đồng cụm hữu hạn ngoài đường chéo.")
        else:
            st.warning("Bộ lọc còn ít hơn 2 mã, chưa đủ để vẽ heatmap co-association. Hãy mở rộng bộ lọc sàn hoặc ngành.")
        cite(ctx.src, rk, f"stability/coassociation_k{k}.csv")
    with st.expander("Kiểm tra replicate 0 (phải trùng P1)"):
        st.json(ctx.src.json(rk, "reference/reference_check.json"))
        cite(ctx.src, rk, "reference/reference_check.json")


@guarded
def _p2a_bank(ctx: Ctx, k: int):
    rk = f"p2a:{ctx.case}"
    s = ctx.src.json(rk, "bank/bank_core_summary.json")
    b = s["by_k"][str(k)]
    if b["n_valid"] == 0:
        st.warning(f"Không có replicate hợp lệ để hiển thị chỉ số của 12 mã lõi tại K = {k}.")
        cite(ctx.src, rk, "bank/bank_core_summary.json")
        return
    jac = b["p1_bank_cluster_jaccard"]
    c = st.columns(4)
    c[0].metric(f"Phân loại 12 mã lõi (K = {k})", b["final"])
    together = b.get("cond_core_all_together_share")
    jaccard = jac.get("jbar_cond")
    c[1].metric("Tỷ lệ replicate đủ 12 mã cùng cụm",
                f"{together:.3f}" if together is not None and np.isfinite(together) else "Thiếu dữ liệu")
    c[2].metric("Cụm P1 chứa lõi: số mã", b["p1_bank_cluster_size"])
    c[3].metric("Cụm P1 chứa lõi: Jaccard / phân loại",
                f"{jaccard:.3f} / {jac['final']}" if jaccard is not None and np.isfinite(jaccard) else "Thiếu dữ liệu")
    st.markdown(
        f"- Trung vị tỷ lệ lõi lớn nhất cùng cụm: **{b['cond_core_max_share_median']}**\n"
        f"- Số cặp lõi (trong 66) có p ≥ 0,80: **{b['cond_n_pairs_p_ge_0_80']}**; p ≥ 0,60: **{b['cond_n_pairs_p_ge_0_60']}**\n"
        f"- Replicate hợp lệ: **{b['n_valid']}/{b['B']}** (thất bại {b['n_failed']}); khi không có replicate thất bại, "
        "cận bảo thủ (worst/best) trùng ước lượng có điều kiện.")
    st.caption("Lưu ý: '12 mã lõi' (phân loại lõi) và 'cụm P1 chứa lõi' (Jaccard của cả cụm) là hai đại lượng khác nhau.")
    if k == reg.PRIMARY_K:
        st.markdown("**Ngưỡng chốt trước tại K = 8**")
        st.json(s["thresholds_K8_prespecified"])
    cite(ctx.src, rk, "bank/bank_core_summary.json")

    pr = ctx.src.csv(rk, f"bank/bank_pairs_k{k}.csv")
    core = list(reg.CORE12)
    pairs = _finite_rows(pr, "p_cond")
    m = pd.DataFrame(np.nan, index=core, columns=core)
    for symbol in core:
        m.loc[symbol, symbol] = 1.0
    for r in pairs.itertuples():
        if r.symbol_a in m.index and r.symbol_b in m.index:
            m.loc[r.symbol_a, r.symbol_b] = m.loc[r.symbol_b, r.symbol_a] = r.p_cond
    if pairs.empty:
        st.warning("Không đủ dữ liệu đã lưu để vẽ heatmap các cặp ngân hàng lõi.")
    else:
        heatmap(m, f"Tỷ lệ replicate từng cặp lõi cùng cụm (K = {k})", vmin=0, vmax=1, cmap="viridis", label="p")
        st.caption(f"Heatmap dùng {len(pairs)}/{len(pr)} cặp có xác suất đồng cụm hữu hạn, "
                   "tính riêng cho từng cặp qua các replicate hợp lệ.")
    cite(ctx.src, rk, f"bank/bank_pairs_k{k}.csv")
    st.markdown("**Mã ngoài lõi thường xuất hiện trong cụm chứa lõi**")
    it = ctx.src.csv(rk, f"bank/bank_intruders_k{k}.csv", dtype={"symbol": str})
    if it.empty:
        st.info("Kết quả đã lưu không có mã ngoài lõi đạt điều kiện hiển thị.")
    else:
        st.dataframe(it.head(40), hide_index=True, height=300)
    cite(ctx.src, rk, f"bank/bank_intruders_k{k}.csv")


# ============================================================================ 7. P2-B
def _near(x: float, d: float, tol: float = 0.05) -> str:
    if x is None or d is None or not np.isfinite([x, d]).all() or d <= 0:
        return ""
    r = abs(x) / d
    return next((f"{t:g}δ" for t in (1.0, 2.0) if abs(r - t) <= tol * t), "")


def page_p2b(ctx: Ctx):
    st.title("Độ nhạy benchmark P2-B (VNINDEX so với B1-LOO)")
    if ctx.branch != "resid":
        st.info("P2-B **không áp dụng** cho nhánh Raw (nhánh Raw không dùng benchmark). Chọn case Residual ở thanh bên.")
        return
    st.markdown(
        "- **B0:** VNINDEX (giống P1/P2-A).\n"
        "- **B1-LOO:** trung bình đều lợi suất log của các mã **khác** mã đang xét, m₍t,i₎ = (S_t − r₍t,i₎)/(n_t − 1).\n"
        "- So sánh trên cùng dữ liệu, cùng quy trình phân cụm; K = 8 là phân tích chính.")
    _p2b_main(ctx)
    k = _local_k(ctx, reg.P2B_KS, "p2b_k")
    _p2b_cluster(ctx, k)
    _p2b_corr(ctx)
    _p2b_bootstrap(ctx)
    _p2b_more(ctx)


@guarded
def _p2b_main(ctx: Ctx):
    rk = f"p2b:{ctx.case}"
    s = ctx.src.json(rk, "summary/sensitivity_summary.json")
    pre = ctx.src.json(rk, "preregistration.json")
    bc = ctx.src.json(rk, "compare/bank_cluster_k8.json")
    d = s["delta"]
    c1, c2, c3 = s["comparison_1"], s["comparison_2"], s["comparison_3"]
    st.subheader(f"Kết quả chính tại K = 8 — nhãn tổng hợp: `{s['aggregate_label']}`")
    st.caption("So sánh B1-LOO với B0 VNINDEX tại K = 8. Δ₁ dùng trung vị tương quan trung bình của 12 mã lõi, "
               "Δ₂ dùng trung vị chênh lệch của 66 cặp lõi, J₃ dùng thành viên cụm chứa lõi trên toàn mẫu.")
    m = st.columns(4)
    has_scale = d is not None and np.isfinite(d) and d > 0
    threshold_value = f"{s['n_min_common_obs']} / {d:.4f} / {2*d:.4f}" if has_scale else "Thiếu dữ liệu"
    with m[0]:
        st.caption("n_min / δ / 2δ")
        st.markdown(f"**{threshold_value}**")
    rows = []
    for cell, short, title, field, comparison in (
        (m[1], "Δ₁", "Δ₁ (trung vị ρ̄ 12 mã lõi)", "delta1", c1),
        (m[2], "Δ₂", "Δ₂ (trung vị 66 cặp lõi)", "delta2", c2),
        (m[3], "J₃", "J₃ (cụm chứa lõi)", "J3", c3),
    ):
        value = comparison.get(field)
        if value is None or not np.isfinite(value):
            cell.metric(title, "Thiếu dữ liệu")
            continue
        label = comparison["label"]
        shown = f"{comparison['J3_exact']} = {value:.4f}" if field == "J3" else f"{value:+.6f}"
        cell.metric(title, shown, label, delta_color="off")
        rows.append({"so_sánh": short, "giá_trị": value, "|Δ|/δ": abs(value) / d if has_scale and field != "J3" else None,
                     "nhãn": label})
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    note = _near(c2["delta2"], d)
    if note:
        st.warning(f"|Δ₂| = {abs(c2['delta2'])/d:.3f}δ, **sát ngưỡng {note}**. "
                   f"Nhãn theo quy tắc đã lưu: `{c2['label']}`.")
    st.caption(s["note"])

    n0, n1 = bc.get("core_count_b0"), bc.get("core_count_b1")
    if n0 == n1 == len(reg.CORE12):
        st.success("**12/12 ngân hàng lõi vẫn ở cùng một cụm** dưới cả B0 và B1 tại K = 8.")
    elif n0 is None or n1 is None or not np.isfinite([n0, n1]).all():
        st.info("Chưa đủ số liệu về số mã lõi cùng cụm dưới cả hai benchmark.")
    else:
        st.info(f"Số mã lõi trong cụm chứa lõi tại K = 8: {n0}/12 dưới B0, {n1}/12 dưới B1.")
    size0, size1 = bc["size_b0"], bc["size_b1"]
    size_change = f"tăng từ {size0} lên {size1} mã" if size1 > size0 else f"{size0} → {size1} mã"
    st.caption(f"Cỡ cụm chứa lõi {size_change}: {len(bc['entered'])} mã thêm vào, "
               f"{len(bc['left'])} mã rời đi. J₃ = {bc['J3_exact']}.")
    st.caption(f"Δ₁ `{c1['label']}` mô tả dịch chuyển của trung vị ρ̄. Thay đổi thành viên cụm được mô tả bằng J₃.")
    with st.expander("Thứ hạng và trung vị tương quan của nhóm lõi"):
        rows = [
            ("Mã lõi trong 30 mã có ρ̄ thấp nhất", c1.get("core_in_bottom30_b0"), c1.get("core_in_bottom30_b1")),
            ("Ngân hàng ICB trong 30 mã có ρ̄ thấp nhất", c1.get("icb_banks_in_bottom30_b0"),
             c1.get("icb_banks_in_bottom30_b1")),
        ]
        stats_b0, stats_b1 = c2.get("rho_b0_min_median_max"), c2.get("rho_b1_min_median_max")
        if stats_b0 and stats_b1 and min(len(stats_b0), len(stats_b1)) >= 2:
            rows.append(("Trung vị ρ của các cặp lõi", stats_b0[1], stats_b1[1]))
        st.dataframe(pd.DataFrame(rows, columns=["Chỉ tiêu", "B0", "B1"]), hide_index=True)
        rank = c1.get("spearman_rho_bar")
        if rank is not None and np.isfinite(rank):
            st.caption(f"Spearman giữa thứ hạng ρ̄ dưới B0 và B1: {rank:.4f}.")
    st.markdown("Diễn đạt theo spec V2 §6.4: nhãn **nhạy** nghĩa là *giả thuyết hiệu ứng cơ học do VNINDEX gia quyền "
                "vốn hóa không bị loại trừ* — không phải bằng chứng nhân quả.")
    with st.expander("Quy tắc phân loại đã chốt trước (preregistration.json)"):
        st.json({"calendar": pre["calendar"], "coverage_threshold": pre["coverage_threshold"],
                 "excluded_sessions": pre["excluded_sessions"], "n_min_common_obs": pre["n_min_common_obs"],
                 "delta": pre["delta"], "delta_note": pre["delta_note"], "rules": pre["rules"]})
    cite(ctx.src, rk, "summary/sensitivity_summary.json", "compare/bank_cluster_k8.json", "preregistration.json")


@guarded
def _p2b_cluster(ctx: Ctx, k: int):
    rk = f"p2b:{ctx.case}"
    rel = f"compare/bank_cluster_k{k}.json"
    bc = ctx.src.json(rk, rel)
    dg = ctx.src.json(rk, "clustering/diagnostics.json")
    l0 = ctx.src.csv(rk, "clustering/labels_k2_k10_b0.csv", dtype={"symbol": str})
    l1 = ctx.src.csv(rk, "clustering/labels_k2_k10_b1.csv", dtype={"symbol": str})
    st.subheader(f"Cụm chứa lõi B0 so với B1 tại K = {k}" + (" (phân tích chính)" if k == 8 else " (chỉ mô tả)"))
    if "members_b0" not in bc or "members_b1" not in bc:
        raise L.SourceError(f"{ctx.src.source_label(rk, rel)}: thiếu danh sách thành viên cụm")
    c0, c1 = set(bc["members_b0"]), set(bc["members_b1"])
    if len(c0) != bc["size_b0"] or len(c1) != bc["size_b1"]:
        raise L.SourceError(f"{ctx.src.source_label(rk, rel)}: thành viên cụm không khớp cỡ cụm trong output")
    inter, union = c0 & c1, c0 | c1
    if not union:
        st.info(f"Chưa có thành viên cụm chứa lõi dưới B0 hoặc B1 tại K = {k}.")
        cite(ctx.src, rk, rel)
        return
    m = st.columns(5)
    m[0].metric("|C⁽⁰⁾| → |C⁽¹⁾|", f"{bc['size_b0']} → {bc['size_b1']}")
    m[1].metric("|∩| / |∪|", f"{len(inter)} / {len(union)}")
    with m[2]:
        st.caption("J₃ (output)")
        st.markdown(f"**{bc['J3_exact']} = {bc['J3']:.4f}**")
    m[3].metric("Lõi trong C⁽¹⁾", f"{bc['core_count_b1']}/12")
    m[4].metric("ARI(B0, B1)", f"{bc['ari_partition']:.4f}")
    st.caption(f"Kiểm tra nhất quán: |∪| = {bc['size_b0']} + {bc['size_b1']} − {len(inter)} = {len(union)}; "
               f"|∩|/|∪| rút gọn = {bc['J3_exact']}.")
    g = ctx.univ.set_index("symbol")
    rows = [{"symbol": s, "trong_C0": s in c0, "trong_C1": s in c1, "board": g.loc[s, "board"],
             "nhóm": "12 ngân hàng lõi" if s in reg.CORE12 else ("Ngân hàng ICB khác" if g.loc[s, "is_bank"]
                                                                   else "Phi ngân hàng")} for s in sorted(union)]
    mem = pd.DataFrame(rows)
    mem["trạng_thái"] = np.where(mem.trong_C0 & mem.trong_C1, "ở cả hai", np.where(mem.trong_C1, "thêm vào (B1)",
                                                                                       "rời đi (chỉ B0)"))
    st.altair_chart(alt.Chart(mem).mark_bar().encode(
        x=alt.X("count():Q", title="Số mã"), y=alt.Y("trạng_thái:N", title=None), color=alt.Color("nhóm:N", title=None),
        tooltip=["trạng_thái", "nhóm", "count()"]).properties(height=140))
    st.caption("Các cột đếm mã trên toàn bộ hợp hai cụm chứa lõi. Jaccard là số mã có mặt ở cả hai cụm chia cho "
               "số mã khác nhau trong hợp. Bộ lọc sàn/ngân hàng chỉ áp dụng cho bảng thành viên.")
    entered, left = len(c1 - c0), len(c0 - c1)
    st.caption(f"K = {k}, mẫu số {len(union)} mã trong hợp: vào {entered}/{len(union)} ({entered/len(union):.1%}), "
               f"ra {left}/{len(union)} ({left/len(union):.1%}).")
    filtered = mem[mem["symbol"].isin(ctx.keep())]
    if filtered.empty:
        st.info("Không có thành viên của hai cụm chứa lõi phù hợp với bộ lọc hiện tại. Hãy đổi bộ lọc sàn hoặc ngành.")
    else:
        st.dataframe(filtered, hide_index=True, height=280)
    sz = pd.concat([l0[f"k{k}"].value_counts().rename_axis("cụm").reset_index(name="số_mã").assign(benchmark="B0"),
                    l1[f"k{k}"].value_counts().rename_axis("cụm").reset_index(name="số_mã").assign(benchmark="B1")])
    st.altair_chart(alt.Chart(sz).mark_bar().encode(
        x=alt.X("cụm:O", title="Cụm"), y=alt.Y("số_mã:Q"), color="benchmark:N", xOffset="benchmark:N",
        tooltip=["benchmark", "cụm", "số_mã"]).properties(height=220, title=f"Cỡ các cụm tại K = {k}"))
    st.caption("Biểu đồ so sánh phân bố kích thước cụm. Cùng số nhãn ở B0 và B1 chưa xác lập hai cụm tương ứng.")
    if k in (2, 8, 10):
        st.markdown(f"Silhouette tại K = {k}: B0 = {dg['b0'][f'silhouette_k{k}']:.6f}, "
                    f"B1 = {dg['b1'][f'silhouette_k{k}']:.6f} (chỉ mô tả). Vi phạm tam giác: B0 = {dg['b0']['n_tri_viol']}, "
                    f"B1 = {dg['b1']['n_tri_viol']}.")
    cite(ctx.src, rk, rel, "clustering/labels_k2_k10_b0.csv", "clustering/labels_k2_k10_b1.csv",
         "clustering/diagnostics.json")


@guarded
def _p2b_corr(ctx: Ctx):
    rk = f"p2b:{ctx.case}"
    st.subheader("Tương quan phần dư dưới B0 và B1")
    cp = ctx.src.csv(rk, "compare/core_pairs.csv")
    cp["cặp"] = cp["symbol_a"] + "–" + cp["symbol_b"]
    points = _finite_rows(cp, "rho_b0", "rho_b1")
    diag = alt.Chart(pd.DataFrame({"x": [-0.1, 0.7], "y": [-0.1, 0.7]})).mark_line(strokeDash=[4, 4], color="gray"
                                                                                   ).encode(x="x:Q", y="y:Q")
    st.caption("Đường chéo là mức giữ nguyên. Điểm phía trên có ρ B1 cao hơn B0, tức Δ = B1 − B0 dương.")
    if points.empty:
        st.info("Chưa đủ hệ số hữu hạn để vẽ các cặp lõi.")
    else:
        st.altair_chart((alt.Chart(points).mark_circle(size=60).encode(
            x=alt.X("rho_b0:Q", title="ρ dưới B0 (VNINDEX)"), y=alt.Y("rho_b1:Q", title="ρ dưới B1-LOO"),
            tooltip=["cặp", "rho_b0", "rho_b1", "diff_b1_minus_b0"]) + diag).properties(
            height=320, title="Các cặp ngân hàng lõi (đường chéo: không đổi)"))
        changes = _finite_rows(points, "diff_b1_minus_b0")
        if not changes.empty:
            labels, magnitude = _extreme_labels(changes.assign(magnitude=changes["diff_b1_minus_b0"].abs()),
                                                "magnitude", "cặp", largest=True)
            st.caption(f"{len(points)}/{len(cp)} cặp được vẽ, {len(changes)} cặp có Δ hữu hạn. "
                       f"|Δ| lớn nhất {magnitude:.4f}: {labels}.")
        else:
            st.info("Các điểm hiển thị chưa có chênh lệch đã lưu hữu hạn.")
    cite(ctx.src, rk, "compare/core_pairs.csv")
    mr = ctx.src.csv(rk, "compare/mean_resid_corr.csv", dtype={"symbol": str})
    mr = mr.merge(ctx.univ[["symbol", "board", "is_bank", "is_core12"]], on="symbol")
    mr["nhóm"] = group_of(mr)
    mv = mr[mr["symbol"].isin(ctx.keep())]
    points = _finite_rows(mv, "rho_bar_b0", "rho_bar_b1")
    st.caption("Mỗi điểm là trung bình tương quan của một mã với các mã còn lại trong mẫu gốc. "
               "Bộ lọc chỉ chọn điểm để hiển thị, còn mẫu số của từng trung bình giữ nguyên.")
    if points.empty:
        st.info("Chưa đủ điểm có cả hai hệ số trung bình sau lọc.")
        cite(ctx.src, rk, "compare/mean_resid_corr.csv")
        return
    pts = alt.Chart(points).mark_circle(opacity=0.7).encode(
        x=alt.X("rho_bar_b0:Q", title="ρ̄ dưới B0"), y=alt.Y("rho_bar_b1:Q", title="ρ̄ dưới B1"),
        color=alt.Color("nhóm:N", title=None), size=alt.condition(alt.datum.symbol == (ctx.symbol or ""),
                                                                   alt.value(220), alt.value(40)),
        tooltip=["symbol", "board", "nhóm", "rho_bar_b0", "rho_bar_b1", "diff_b1_minus_b0"])
    st.altair_chart(pts.properties(height=340, title="ρ̄ của từng mã (trung bình tương quan phần dư với 299 mã còn lại)"))
    changes = _finite_rows(points, "diff_b1_minus_b0")
    if not changes.empty:
        st.caption(f"{len(points)} điểm sau lọc, {len(mv) - len(points)} mã thiếu tọa độ hữu hạn. "
                   f"Trung vị Δ B1 − B0 trên {len(changes)} điểm có Δ: {changes['diff_b1_minus_b0'].median():+.4f}.")
        ticker = changes[changes["symbol"].eq(ctx.symbol)]
        if not ticker.empty:
            st.caption(f"Mã đang làm nổi bật {ctx.symbol}: Δ B1 − B0 {ticker.iloc[0]['diff_b1_minus_b0']:+.4f}.")
    else:
        st.info("Các điểm sau lọc chưa có chênh lệch đã lưu hữu hạn.")
    st.dataframe(mv.sort_values("rho_bar_b0"), hide_index=True, height=260)
    cite(ctx.src, rk, "compare/mean_resid_corr.csv")


@guarded
def _p2b_bootstrap(ctx: Ctx):
    rk = f"p2b:{ctx.case}"
    b = ctx.src.json(rk, "compare/bootstrap_reference_k8.json")
    s = ctx.src.json(rk, "summary/sensitivity_summary.json")
    q = b["replicate_J_min_q25_median_q75_max"]
    st.subheader("Đối chiếu mô tả với dao động Bootstrap của P2-A (K = 8)")
    st.caption("Cùng lấy cụm P1/B0 làm mốc. J₃ ghép với cụm chứa lõi của B1. "
               "Bootstrap ghép với cụm có Jaccard lớn nhất trong từng replicate. Vị trí trên thang Jaccard chỉ có ý nghĩa mô tả.")
    j3 = s["comparison_3"]["J3"]
    share = b["share_le_J3"]
    n = b["n_valid_replicates"]
    if (n is None or not np.isfinite(n) or n <= 0 or q is None or len(q) != 5
            or not np.isfinite(np.asarray([*q, j3, share], dtype=float)).all()):
        st.warning("Không đủ thống kê bootstrap đã lưu để đối chiếu Jaccard với J₃.")
        cite(ctx.src, rk, "compare/bootstrap_reference_k8.json")
        return
    df = pd.DataFrame({"thống_kê": ["min", "q25", "trung vị", "q75", "max"], "Jaccard": q})
    scale = alt.Scale(domain=[0, 1])
    height = 104
    color = "#B42335"
    left = j3 > 0.5
    ticks = alt.Chart(df).mark_tick(thickness=3, size=30).encode(
        x=alt.X("Jaccard:Q", title="Jaccard", scale=scale), tooltip=["thống_kê", "Jaccard"])
    reference = alt.Chart(pd.DataFrame({"J3": [j3], "nhãn": [f"J₃ = {j3:.4f}"]})).encode(
        x=alt.X("J3:Q", title="Jaccard", scale=scale))
    rule = reference.mark_rule(color=color, strokeWidth=3, strokeDash=[6, 3]).encode(
        y=alt.value(28), y2=alt.value(height))
    label = reference.mark_text(color=color, fontWeight="bold", fontSize=14,
                                align="right" if left else "left", dx=-7 if left else 7).encode(
        y=alt.value(16), text="nhãn:N")
    st.altair_chart((ticks + rule + label).properties(height=height))
    st.markdown(f"Jaccard từng replicate P2-A (cụm P1 chứa lõi so với cụm khớp nhất): min/q25/trung vị/q75/max = "
                f"{', '.join(f'{x:.3f}' for x in q)}. J₃ (vạch đỏ đứt nét) = {j3:.4f}. Tỷ lệ replicate có Jaccard ≤ J₃: "
                f"**{share*n:.0f}/{n} ({share:.1%})**.")
    st.caption(b["note"] + " Không thay đổi phân loại của P2-A.")
    cite(ctx.src, rk, "compare/bootstrap_reference_k8.json")


@guarded
def _p2b_more(ctx: Ctx):
    rk = f"p2b:{ctx.case}"
    with st.expander("β và R² của từng mã dưới B0 và B1"):
        b0 = ctx.src.csv(rk, "ols/betas_b0.csv", dtype={"symbol": str})
        b1 = ctx.src.csv(rk, "ols/betas_b1.csv", dtype={"symbol": str})
        b = b0[["symbol", "beta", "r2"]].merge(b1[["symbol", "beta", "r2"]], on="symbol", suffixes=("_b0", "_b1"))
        b = b.merge(ctx.univ[["symbol", "is_bank", "is_core12"]], on="symbol")
        b["nhóm"] = group_of(b)
        points = _finite_rows(b, "beta_b0", "beta_b1")
        st.caption("β đo độ nhạy của lợi suất theo benchmark. R² là tỷ phần biến thiên lợi suất được mô hình giải thích. "
                   "Biểu đồ β dùng toàn mẫu, còn bảng áp dụng lọc sàn/ngân hàng.")
        if points.empty:
            st.info("Chưa đủ điểm có β hữu hạn ở cả hai benchmark.")
        else:
            st.altair_chart(alt.Chart(points).mark_circle(opacity=0.6).encode(
                x=alt.X("beta_b0:Q", title="β dưới B0"), y=alt.Y("beta_b1:Q", title="β dưới B1"), color="nhóm:N",
                tooltip=["symbol", "beta_b0", "beta_b1", "r2_b0", "r2_b1"]).properties(height=300))
            st.caption(f"Toàn mẫu: {len(points)}/{len(b)} mã có cặp β hữu hạn. "
                       f"Trung vị β B0 → B1: {points['beta_b0'].median():.4f} → {points['beta_b1'].median():.4f}.")
        filtered = b[b["symbol"].isin(ctx.keep())]
        if filtered.empty:
            st.info("Không có mã phù hợp với bộ lọc của bảng hệ số.")
        else:
            st.dataframe(filtered, hide_index=True, height=240)
        cite(ctx.src, rk, "ols/betas_b0.csv", "ols/betas_b1.csv")
    with st.expander("Độ phủ hằng ngày (số mã có lợi suất mỗi phiên)"):
        cv = ctx.src.csv(rk, "coverage/daily_coverage.csv", parse_dates=["date"])
        thr = ctx.src.json(rk, "preregistration.json")["coverage_threshold"]
        st.altair_chart((alt.Chart(cv).mark_line().encode(x=alt.X("date:T", title=None), y=alt.Y(
            "n_t:Q", title="n_t", scale=alt.Scale(domain=[thr - 10, 300])), tooltip=["date", "n_t", "eligible"])
            + alt.Chart(pd.DataFrame({"y": [thr]})).mark_rule(color="red", strokeDash=[4, 3]).encode(y="y:Q")
        ).properties(height=220))
        status = cv["eligible"].dropna()
        st.caption(f"Ngưỡng độ phủ đã lưu (vạch đỏ) = {thr} mã. "
                   + (f"Số phiên bị loại: {int(status.eq(0).sum())}/{len(status)} phiên có trạng thái."
                      if not status.empty else "Chưa có trạng thái đủ điều kiện theo phiên."))
        cite(ctx.src, rk, "coverage/daily_coverage.csv", "preregistration.json")
    with st.expander("Kiểm tra B0 = P1 và kiểm tra B1-LOO (output của run)"):
        st.json(ctx.src.json(rk, "reference/reference_check_b0.json"))
        st.json(ctx.src.json(rk, "benchmark/b1_loo_check.json"))
        cite(ctx.src, rk, "reference/reference_check_b0.json", "benchmark/b1_loo_check.json")


# ============================================================================ 8. Kết luận
def page_conclusion(ctx: Ctx):
    st.title("So sánh và kết luận nghiên cứu")
    st.info(NO_CAUSAL)
    _summary_matrix(ctx)
    _report_quotes(ctx)
    show_limits()


@guarded
def _summary_matrix(ctx: Ctx):
    st.subheader("Bảng tổng hợp 4 case tại K = 8 (giá trị và nhãn lấy nguyên từ output)")
    rows = []
    for c in reg.CASES:
        p1 = ctx.src.csv(f"p1:{c}", "diagnostics/silhouette_by_k.csv").set_index("k").loc[8]
        ari = ctx.src.csv(f"p2a:{c}", "stability/ari_summary.csv").set_index("K").loc[8]
        bk = ctx.src.json(f"p2a:{c}", "bank/bank_core_summary.json")["by_k"]["8"]
        row = {"case": reg.case_label(c), "P1 silhouette": round(float(p1["silhouette_mean"]), 4),
               "P1 cụm lớn nhất": int(p1["largest_cluster_size"]), "P1 cụm chứa lõi (số mã)": bk["p1_bank_cluster_size"],
               "P2-A ARI trung vị": round(float(ari["median"]), 4), "P2-A 12 mã lõi": bk["final"],
               "P2-A cụm chứa lõi (J̄ / nhãn)": f"{bk['p1_bank_cluster_jaccard']['jbar_cond']:.3f} / "
                                              f"{bk['p1_bank_cluster_jaccard']['final']}"}
        if c in reg.P2B_CASES:
            s = ctx.src.json(f"p2b:{c}", "summary/sensitivity_summary.json")
            bc = ctx.src.json(f"p2b:{c}", "compare/bank_cluster_k8.json")
            row["P2-B nhãn tổng hợp"] = s["aggregate_label"]
            row["P2-B cụm chứa lõi B0→B1"] = f"{bc['size_b0']} → {bc['size_b1']} (lõi {bc['core_count_b1']}/12)"
        else:
            row["P2-B nhãn tổng hợp"] = "không áp dụng"
            row["P2-B cụm chứa lõi B0→B1"] = "không áp dụng"
        rows.append(row)
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption("Nguồn: `diagnostics/silhouette_by_k.csv` (P1), `stability/ari_summary.csv`, `bank/bank_core_summary.json` "
               "(P2-A), `summary/sensitivity_summary.json`, `compare/bank_cluster_k8.json` (P2-B) của từng run đã ghim "
               "(xem trang Tổng quan).")


@guarded
def _report_quotes(ctx: Ctx):
    st.subheader("Kết luận trích nguyên văn từ báo cáo cuối")
    st.caption("Văn bản dưới đây được trích nguyên văn từ báo cáo đã ghim SHA-256; Dashboard không viết kết luận mới.")
    for key, secs in (("report_p2a", ("13.", "12.")), ("report_p2b", ("9.", "8."))):
        spec = ctx.src.standalone[key]
        for h in secs:
            text = L.report_section(ctx.src, key, h)
            title = text.splitlines()[0].lstrip("# ").strip()
            with st.expander(f"{spec['desc']} — {title}", expanded=(h in ("13.", "9."))):
                st.markdown(text)
                st.caption(f"Nguồn: `{spec['path']}` (SHA-256 {spec['sha256'][:16]}…)")
