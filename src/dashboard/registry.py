"""Danh sách nguồn ĐÃ GHIM cho Dashboard Chế độ 1 (chỉ đọc).

Quy tắc
- Dashboard chỉ đọc các run và file liệt kê ở đây. Không tìm "run mới nhất", không nhận đường dẫn từ người dùng.
- Mỗi run được ghim bằng SHA-256 của chính file ``SHA256SUMS.txt`` của run. File con được kiểm với dòng tương ứng
  trong ``SHA256SUMS.txt`` đã được xác thực. File đứng riêng (universe, cờ dữ liệu, báo cáo) được ghim SHA trực tiếp.
- Tên run trùng với hằng số trong code phân tích (``clustering.PC_RUN_NAME``/``RC_RUN_NAME``, ``stability.P1_RUNS``,
  ``benchmark_sensitivity.P2A_LABEL_PINS``); test ``tests/test_dashboard_readonly.py`` kiểm tra điều này.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"

PERIODS = ("bear_2022", "normal_2024")
BRANCHES = ("raw", "resid")
CASES = tuple(f"{b}_{p}" for p in PERIODS for b in BRANCHES)  # raw_bear_2022, resid_bear_2022, ...
P2B_CASES = ("resid_bear_2022", "resid_normal_2024")
PERIOD_LABEL = {"bear_2022": "Bear 2022", "normal_2024": "Normal 2024"}
BRANCH_LABEL = {"raw": "Raw", "resid": "Residual"}
CORE12 = ("ACB", "BID", "CTG", "MBB", "MSB", "OCB", "SHB", "STB", "TCB", "TPB", "VIB", "VPB")
BANK_ICB = 8355
K_RANGE = tuple(range(2, 11))
P2A_KS = (2, 8, 10)
P2B_KS = (2, 8, 10)
PRIMARY_K = 8


def case_label(case: str) -> str:
    branch, period = case.split("_", 1)
    return f"{BRANCH_LABEL[branch]} · {PERIOD_LABEL[period]}"


# ---- Run đã ghim: khóa -> (giai đoạn, tên thư mục trong data/processed, SHA-256 của SHA256SUMS.txt)
RUNS: dict[str, dict] = {
    "rc": {"phase": "Lợi suất & tương quan (dữ liệu)",
           "dir": "return_correlation_20261126T111414_487194Z",
           "sums_sha256": "3cc5f44b654bc735ea8a036d44842b86b0319e0382185173a4ae33d109dd8e43"},
    "pc": {"phase": "Tiền phân cụm (Raw/Residual)",
           "dir": "pre_clustering_20261126T113104_788184Z",
           "sums_sha256": "6a58c993ad2afbeaaf1ad3edbda81b3395544ba1e7f2bc7b7ae2272893495c30"},
    "p1:raw_bear_2022": {"phase": "P1 phân cụm", "dir": "clustering_pilot_raw_bear_2022_20261128T044548_452420Z",
                         "sums_sha256": "68291d0561aaa81fd43f27358bf61e3a56afc4a266825181eace53a9e92fc146"},
    "p1:raw_normal_2024": {"phase": "P1 phân cụm", "dir": "clustering_pilot_raw_normal_2024_20261128T060226_949785Z",
                           "sums_sha256": "b09cd5afad0b3c3d6ce048189132ee2e676e2df62af5cc5e4c2801e0cd823141"},
    "p1:resid_bear_2022": {"phase": "P1 phân cụm", "dir": "clustering_pilot_resid_bear_2022_20261128T061201_298457Z",
                           "sums_sha256": "0c16c7dda24d557988c7fa8fc20abeded8310eaf14d7355074c4b9191ba1e9ad"},
    "p1:resid_normal_2024": {"phase": "P1 phân cụm",
                             "dir": "clustering_pilot_resid_normal_2024_20261128T062135_264555Z",
                             "sums_sha256": "b88d22d1138f9e941a3915f00f2816172215f38aa56b5d7b63664ce365cc381a"},
    "p2a:raw_bear_2022": {"phase": "P2-A độ ổn định Bootstrap",
                          "dir": "stability_raw_bear_2022_B300_L6_20261128T130606_128133Z",
                          "sums_sha256": "f97e2d8abce9f8d53f56b3fa1c53f5625c29aa488ef9f242f5a60cedc20c340f"},
    "p2a:raw_normal_2024": {"phase": "P2-A độ ổn định Bootstrap",
                            "dir": "stability_raw_normal_2024_B300_L6_20261128T135412_048246Z",
                            "sums_sha256": "af602ff9a8a5b753324193db361535b31a9ab1074520dc1fbbd0c5efd4f53317"},
    "p2a:resid_bear_2022": {"phase": "P2-A độ ổn định Bootstrap",
                            "dir": "stability_resid_bear_2022_B300_L6_20261128T121525_182047Z",
                            "sums_sha256": "354e37c88db14656aba49a2ac3ba392f22b6c7057d39a55d787dce8f52cbc3e1"},
    "p2a:resid_normal_2024": {"phase": "P2-A độ ổn định Bootstrap",
                              "dir": "stability_resid_normal_2024_B300_L6_20261128T144251_926592Z",
                              "sums_sha256": "3560866dc9cc81a76189cd768b8b7e76741b2d466069877f1d5b0566be466613"},
    "p2b:resid_bear_2022": {"phase": "P2-B độ nhạy benchmark",
                            "dir": "benchmark_sensitivity_resid_bear_2022_20261129T083404_548606Z",
                            "sums_sha256": "75f8411748aac16c1c79e82cffb057c86ca255bfd78bfd0a3975a614c4bc34e8"},
    "p2b:resid_normal_2024": {"phase": "P2-B độ nhạy benchmark",
                              "dir": "benchmark_sensitivity_resid_normal_2024_20261129T085145_672777Z",
                              "sums_sha256": "c341d5316ed662f09766ff9d77fa3375f18b58761e8726f54e9e7529b86bac64"},
}

# ---- File đứng riêng: khóa -> (đường dẫn tương đối từ ROOT, SHA-256 ghim)
STANDALONE: dict[str, dict] = {
    "universe": {"path": "data/reference/stock_universe_ssi_pilot_prices_20261125T093611_548635Z.csv",
                 "sha256": "60715c2b91ff3195fd5ac523a28b735a6d44cf893f84b3d918cfc73b72136f47",
                 "desc": "Universe SSI (sàn, mã ICB) — snapshot 25/11/2026"},
    "quality_flags": {"path": "data/processed/data_quality_flags.json",
                      "sha256": "ecffb05c92cb6ef55604889f383e7e88f2746bc7a7eda80987ff0723055396df",
                      "desc": "Cờ chất lượng dữ liệu đã duyệt"},
    "report_p2a": {"path": "reports/P2A_FINAL_FOUR_CASE_COMPARATIVE_REPORT.md",
                   "sha256": "dc408a7a88b1d9e9bc6034830819e4c00f9018faa9a237043565c4105873d288",
                   "desc": "Báo cáo cuối P2-A (4 case)"},
    "report_p2b": {"path": "reports/P2B_FINAL_COMPARATIVE_REPORT.md",
                   "sha256": "ea607615049290383f1b1a61caca4da9e104900a9aa009291e931c15c9be14c0",
                   "desc": "Báo cáo cuối P2-B V2"},
}


def _p1_files(case: str) -> list[str]:
    return ["manifest.json", "metadata/run_config.json", "reference/cluster_labels_k2_k10.csv",
            "diagnostics/silhouette_by_k.csv", "diagnostics/cluster_sizes_by_k.csv",
            "diagnostics/cluster_by_exchange.csv", "diagnostics/input_validation.json",
            f"figures/dendrogram_{case}_average.png"]


def _p2a_files(case: str) -> list[str]:
    out = ["manifest.json", "metadata/run_config.json", "reference/reference_check.json",
           "stability/ari_summary.csv", "stability/triangle_summary.csv", "bank/bank_core_summary.json"]
    for k in P2A_KS:
        out += [f"stability/jaccard_by_cluster_k{k}.csv", f"stability/stock_stability_k{k}.csv",
                f"stability/size_distribution_k{k}.csv", f"stability/coassociation_k{k}.csv",
                f"bank/bank_pairs_k{k}.csv", f"bank/bank_intruders_k{k}.csv"]
    return out


def _p2b_files() -> list[str]:
    out = ["manifest.json", "metadata/run_config.json", "preregistration.json", "summary/sensitivity_summary.json",
           "compare/core_pairs.csv", "compare/mean_resid_corr.csv", "compare/bootstrap_reference_k8.json",
           "clustering/diagnostics.json", "clustering/labels_k2_k10_b0.csv", "clustering/labels_k2_k10_b1.csv",
           "ols/betas_b0.csv", "ols/betas_b1.csv", "coverage/daily_coverage.csv",
           "reference/reference_check_b0.json", "benchmark/b1_loo_check.json"]
    out += [f"compare/bank_cluster_k{k}.json" for k in P2B_KS]
    return out


def _rc_files() -> list[str]:
    out = ["manifest.json", "metadata/main_symbols.csv"]
    for p in PERIODS:
        out += [f"metadata/main_{p}_quality.json", f"metadata/main_{p}_quality_by_symbol.csv"]
    return out


def _pc_files() -> list[str]:
    out = ["manifest.json", "correlation/summary_raw_vs_resid.csv", "correlation/period_stability_raw_vs_resid.csv",
           "bootstrap/summary_ci.csv", "bootstrap/summary_diff_bear_minus_normal.csv"]
    for p in PERIODS:
        out += [f"market_model/{p}_market_model_coefficients.csv", f"market_model/{p}_market_model_summary.json"]
        for b in BRANCHES:
            out += [f"correlation/{p}_{b}_pearson.csv", f"correlation/{p}_{b}_by_exchange_group.csv",
                    f"matrix_checks/{p}_{b}_checks.json"]
    return out


def required_files() -> dict[str, list[str]]:
    """Khóa run -> danh sách file bắt buộc mà Dashboard đọc (đường dẫn tương đối trong run)."""
    req = {"rc": _rc_files(), "pc": _pc_files()}
    for c in CASES:
        req[f"p1:{c}"] = _p1_files(c)
        req[f"p2a:{c}"] = _p2a_files(c)
    for c in P2B_CASES:
        req[f"p2b:{c}"] = _p2b_files()
    return req


REQUIRED = required_files()
