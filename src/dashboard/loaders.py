"""Lớp đọc CHỈ ĐỌC, có kiểm SHA-256, cho Dashboard Chế độ 1.

- Mọi file được đọc **một lần** dưới dạng bytes (mở chế độ ``"rb"``), băm SHA-256 trên đúng các bytes đó, rồi mới phân tích
  (parse) từ bộ nhớ, nên nội dung hiển thị chính là nội dung đã được kiểm.
- Chỉ đọc file có trong danh sách bắt buộc của ``registry``. File thiếu, sai SHA, hoặc không có trong
  ``SHA256SUMS.txt`` đã xác thực đều bị từ chối bằng ``SourceError`` (kèm thông báo rõ ràng).
- Module này không ghi file, không gọi mạng, không import code phân tích và không tính lại kết quả nghiên cứu.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

import numpy as np
import pandas as pd

from src.dashboard import registry as reg

_SUMS_LINE = re.compile(r"^([0-9a-f]{64}) [ *](.+)$")


class SourceError(Exception):
    """Nguồn bị từ chối: thiếu file, sai SHA-256, hoặc ngoài danh sách đã ghim."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_bytes(path: Path, label: str, missing: str) -> bytes:
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except FileNotFoundError as exc:
        raise SourceError(missing) from exc
    except PermissionError as exc:
        raise SourceError(f"Không có quyền đọc {label}.") from exc
    except OSError as exc:
        raise SourceError(f"Không đọc được {label} ({exc.strerror or type(exc).__name__}).") from exc


def parse_sums(text: str) -> dict[str, str]:
    """Phân tích SHA256SUMS.txt (``<sha>  <path>`` hoặc ``<sha> *<path>``). Dòng sai định dạng hoặc trùng → lỗi."""
    out: dict[str, str] = {}
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        m = _SUMS_LINE.match(line.rstrip("\r"))
        if not m:
            raise SourceError(f"SHA256SUMS.txt dòng {i} sai định dạng")
        sha, rel = m.group(1), m.group(2).strip().replace("\\", "/")
        if rel in out:
            raise SourceError(f"SHA256SUMS.txt có đường dẫn trùng: {rel}")
        out[rel] = sha
    return out


def _safe_rel(rel: str) -> str:
    p = PurePosixPath(rel.replace("\\", "/"))
    if p.is_absolute() or ".." in p.parts or not p.parts:
        raise SourceError(f"Đường dẫn không hợp lệ: {rel}")
    return str(p)


@dataclass
class Sources:
    """Truy cập nguồn đã ghim. Tham số mặc định = registry thật; test có thể truyền thư mục tạm."""
    root: Path = reg.ROOT
    proc: Path = reg.PROC
    runs: dict = field(default_factory=lambda: reg.RUNS)
    standalone: dict = field(default_factory=lambda: reg.STANDALONE)
    required: dict = field(default_factory=lambda: reg.REQUIRED)
    _sums: dict = field(default_factory=dict, repr=False)
    _cache: dict = field(default_factory=dict, repr=False)

    # ---------------------------------------------------------------- kiểm SHA
    def run_dir(self, run_key: str) -> Path:
        if run_key not in self.runs:
            raise SourceError(f"Run không có trong danh sách ghim: {run_key}")
        return self.proc / self.runs[run_key]["dir"]

    def run_sums(self, run_key: str) -> dict[str, str]:
        if run_key in self._sums:
            return self._sums[run_key]
        d = self.run_dir(run_key)
        p = d / "SHA256SUMS.txt"
        label = f"SHA256SUMS.txt của run {d.name}"
        data = _read_bytes(p, label, f"Thiếu {label}")
        got = sha256_bytes(data)
        if got != self.runs[run_key]["sums_sha256"]:
            raise SourceError(f"SHA256SUMS.txt của run {self.runs[run_key]['dir']} sai SHA-256 "
                              f"(ghim {self.runs[run_key]['sums_sha256'][:12]}…, thực tế {got[:12]}…)")
        try:
            sums = parse_sums(data.decode("utf-8"))
        except (UnicodeError, SourceError) as exc:
            raise SourceError(f"{label}: {exc}") from exc
        self._sums[run_key] = sums
        return sums

    def run_bytes(self, run_key: str, rel: str) -> bytes:
        rel = _safe_rel(rel)
        key = ("run", run_key, rel)
        if key in self._cache:
            return self._cache[key]
        self.run_dir(run_key)  # run phải nằm trong danh sách ghim
        if rel not in self.required.get(run_key, ()):
            raise SourceError(f"File không có trong danh sách bắt buộc của {run_key}: {rel}")
        sums = self.run_sums(run_key)
        name = self.runs[run_key]["dir"]
        if rel not in sums:
            raise SourceError(f"{name}/{rel} không có trong SHA256SUMS.txt")
        p = self.run_dir(run_key) / rel
        label = f"{name}/{rel}"
        data = _read_bytes(p, label, f"Thiếu file {label}")
        got = sha256_bytes(data)
        if got != sums[rel]:
            raise SourceError(f"Sai SHA-256: {name}/{rel} (kỳ vọng {sums[rel][:12]}…, thực tế {got[:12]}…)")
        self._cache[key] = data
        return data

    def standalone_bytes(self, key: str) -> bytes:
        ck = ("standalone", key)
        if ck in self._cache:
            return self._cache[ck]
        if key not in self.standalone:
            raise SourceError(f"Nguồn không có trong danh sách ghim: {key}")
        spec = self.standalone[key]
        p = self.root / _safe_rel(spec["path"])
        data = _read_bytes(p, spec["path"], f"Thiếu file {spec['path']}")
        got = sha256_bytes(data)
        if got != spec["sha256"]:
            raise SourceError(f"Sai SHA-256: {spec['path']} (ghim {spec['sha256'][:12]}…, thực tế {got[:12]}…)")
        self._cache[ck] = data
        return data

    def source_label(self, run_key: str, rel: str) -> str:
        return f"{self.runs[run_key]['dir']}/{rel}"

    def verify_all(self) -> pd.DataFrame:
        """Kiểm toàn bộ file bắt buộc. Trả bảng trạng thái; không ném lỗi."""
        rows = []
        for run_key, files in self.required.items():
            for rel in files:
                try:
                    self.run_bytes(run_key, rel)
                    rows.append({"nhóm": run_key, "run": self.runs[run_key]["dir"], "file": rel,
                                 "trạng_thái": "Đạt", "chi_tiết": ""})
                except SourceError as e:
                    rows.append({"nhóm": run_key, "run": self.runs.get(run_key, {}).get("dir", "?"), "file": rel,
                                 "trạng_thái": "Từ chối", "chi_tiết": str(e)})
        for key, spec in self.standalone.items():
            try:
                self.standalone_bytes(key)
                rows.append({"nhóm": key, "run": "—", "file": spec["path"], "trạng_thái": "Đạt", "chi_tiết": ""})
            except SourceError as e:
                rows.append({"nhóm": key, "run": "—", "file": spec["path"], "trạng_thái": "Từ chối",
                             "chi_tiết": str(e)})
        return pd.DataFrame(rows)

    # ---------------------------------------------------------------- phân tích (parse)
    def csv(self, run_key: str, rel: str, *, required_columns=(), **kw) -> pd.DataFrame:
        data = self.run_bytes(run_key, rel)
        label = self.source_label(run_key, rel)
        try:
            df = pd.read_csv(io.BytesIO(data), **kw)
        except (UnicodeError, ValueError) as exc:
            raise SourceError(f"{label}: không đọc được bảng CSV ({exc}).") from exc
        missing = sorted(set(required_columns) - set(df.columns))
        if missing:
            raise SourceError(f"{label}: thiếu cột bắt buộc {', '.join(missing)}.")
        return df

    def json(self, run_key: str, rel: str):
        data = self.run_bytes(run_key, rel)
        try:
            value = json.loads(data.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise SourceError(f"{self.source_label(run_key, rel)}: JSON không hợp lệ ({exc}).") from exc
        if not isinstance(value, dict):
            raise SourceError(f"{self.source_label(run_key, rel)}: cần một đối tượng JSON.")
        return value

    def matrix(self, run_key: str, rel: str) -> pd.DataFrame:
        """Ma trận vuông có nhãn hàng/cột; kiểm nhãn hàng = nhãn cột."""
        df = self.csv(run_key, rel, index_col=0)
        df.index = df.index.astype(str)
        df.columns = df.columns.astype(str)
        if list(df.index) != list(df.columns):
            raise SourceError(f"{self.source_label(run_key, rel)}: nhãn hàng khác nhãn cột")
        try:
            return df.astype(float)
        except (TypeError, ValueError) as exc:
            raise SourceError(f"{self.source_label(run_key, rel)}: ma trận có giá trị không phải số.") from exc


# ==================================================================== loader theo chủ đề
def universe(src: Sources, symbols: list[str]) -> pd.DataFrame:
    """Sàn và mã ICB cho đúng danh sách 300 mã nghiên cứu (từ universe đã ghim)."""
    data = src.standalone_bytes("universe")
    path = src.standalone["universe"]["path"]
    try:
        u = pd.read_csv(io.BytesIO(data), dtype={"symbol": str})
    except (UnicodeError, ValueError) as exc:
        raise SourceError(f"{path}: không đọc được bảng universe ({exc}).") from exc
    missing_columns = sorted({"symbol", "board", "icbCode", "icbName"} - set(u.columns))
    if missing_columns:
        raise SourceError(f"{path}: thiếu cột bắt buộc {', '.join(missing_columns)}.")
    u = u.set_index("symbol")
    missing = [s for s in symbols if s not in u.index]
    if missing:
        raise SourceError(f"Universe thiếu {len(missing)} mã nghiên cứu, ví dụ {missing[:5]}")
    out = u.loc[symbols, ["board", "icbCode", "icbName"]].copy()
    try:
        out["is_bank"] = out["icbCode"].astype(int) == reg.BANK_ICB
    except (TypeError, ValueError) as exc:
        raise SourceError(f"{path}: cột icbCode có mã thiếu hoặc không hợp lệ.") from exc
    out["is_core12"] = out.index.isin(reg.CORE12)
    out.index.name = "symbol"
    return out.reset_index()


def main_symbols(src: Sources) -> pd.DataFrame:
    return src.csv("rc", "metadata/main_symbols.csv", required_columns=("symbol",), dtype={"symbol": str})


def quality_flags(src: Sources) -> dict:
    data = src.standalone_bytes("quality_flags")
    path = src.standalone["quality_flags"]["path"]
    try:
        value = json.loads(data.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise SourceError(f"{path}: JSON cờ chất lượng không hợp lệ ({exc}).") from exc
    if not isinstance(value, dict) or not isinstance(value.get("flags"), list):
        raise SourceError(f"{path}: thiếu danh sách bắt buộc flags.")
    return value


def report_section(src: Sources, key: str, heading_prefix: str) -> str:
    """Trích NGUYÊN VĂN một mục cấp 2 (``## <số>.``) của báo cáo đã ghim, đến trước mục cấp 2 kế tiếp."""
    data = src.standalone_bytes(key)
    try:
        text = data.decode("utf-8")
    except UnicodeError as exc:
        raise SourceError(f"{src.standalone[key]['path']}: không đọc được văn bản UTF-8.") from exc
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith(f"## {heading_prefix}")), None)
    if start is None:
        raise SourceError(f"Không tìm thấy mục '## {heading_prefix}' trong {src.standalone[key]['path']}")
    end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    return "\n".join(lines[start:end]).strip()


def upper_values(m: pd.DataFrame) -> np.ndarray:
    """Các phần tử ngoài đường chéo (tam giác trên) của ma trận đã lưu — chỉ để vẽ phân bố, không ước lượng lại."""
    a = m.to_numpy()
    iu = np.triu_indices_from(a, k=1)
    v = a[iu]
    return v[np.isfinite(v)]


def order_symbols(symbols: list[str], mode: str, board: dict | None = None, labels: dict | None = None) -> list[str]:
    """Thứ tự hiển thị heatmap: 'symbol' | 'board' | 'cluster'. Chỉ sắp xếp, không đổi giá trị."""
    if mode == "symbol":
        return sorted(symbols)
    if mode == "board":
        rank = {"HOSE": 0, "HNX": 1, "UPCOM": 2}
        return sorted(symbols, key=lambda s: (rank.get((board or {}).get(s), 9), s))
    if mode == "cluster":
        if not labels:
            raise SourceError("Thiếu nhãn cụm để sắp xếp")
        return sorted(symbols, key=lambda s: (int(labels[s]), s))
    raise SourceError(f"Kiểu sắp xếp không hợp lệ: {mode}")
