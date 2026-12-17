import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  ArrowUpRight,
  Bookmark,
  Check,
  ChevronDown,
  CircleDollarSign,
  Database,
  Layers3,
  LayoutDashboard,
  PanelLeft,
  RefreshCw,
  Search,
  SlidersHorizontal,
  TrendingUp,
  X,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Card } from "./components/ui/card";
import { Input } from "./components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "./components/ui/table";
import "./style.css";

const fmt = (n, digits = 2) =>
  n == null
    ? "—"
    : n.toLocaleString("vi-VN", {
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      });
const cash = (n) => (n == null ? "—" : fmt(n) + " USD");
const statusMeta = {
  live: ["Dữ liệu thị trường trực tiếp", "live"],
  cache: ["Dữ liệu thị trường (bộ đệm)", "cache"],
  partial: ["Dữ liệu một phần (có số mẫu)", "stale"],
  stale_cache: ["Bộ đệm cũ (dự phòng)", "stale"],
  demo: ["Dữ liệu minh họa", "demo"],
};
const badgeFor = (data) => {
  if (!data || data.demo) return statusMeta.demo;
  return statusMeta[data.data_status] || statusMeta.live;
};
const formatUpdated = (iso) => {
  if (!iso) return "Dữ liệu tĩnh minh họa";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("vi-VN", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
};
const pages = [
  ["overview", "Tổng quan", LayoutDashboard],
  ["models", "Mô hình định giá", Layers3],
  ["inputs", "Dữ liệu đầu vào", Database],
  ["sectors", "So sánh ngành", SlidersHorizontal],
  ["watch", "Danh sách theo dõi", Bookmark],
];
const modelInfo = [
  ["So sánh ngành", "Doanh thu năm × P/S giả định"],
  ["NVT", "Giá trị giao dịch on-chain mỗi ngày × 60"],
  ["DCF", "Doanh thu năm × 1,03 / (0,20 − 0,03)"],
];
function spreadMeta(rawSpread, fair) {
  const spread = fair == null ? null : rawSpread;
  if (spread == null)
    return { text: "—", label: "Chưa đủ dữ liệu", tone: "missing" };
  const text = (spread > 0 ? "+" : "") + fmt(spread, 1) + "%";
  if (spread > 50)
    return { text, label: "Cao hơn nhiều so với vùng ước tính", tone: "very-high" };
  if (spread > 20)
    return { text, label: "Cao hơn vùng giá ước tính", tone: "high" };
  if (spread < -20)
    return { text, label: "Thấp hơn vùng giá ước tính", tone: "low" };
  return { text, label: "Trong vùng giá ước tính", tone: "fair" };
}
function SpreadPill({ spread, fair }) {
  const meta = spreadMeta(spread, fair);
  return (
    <span className={"spread-pill " + meta.tone}>
      <i />
      {meta.label}
    </span>
  );
}
async function read(url, signal) {
  let response;
  try {
    response = await fetch(url, { signal });
  } catch (e) {
    if (e.name === "AbortError") throw e;
    throw Error("Không kết nối được máy chủ. Vui lòng thử lại.");
  }
  if (!response.ok) throw Error("Không tải được dữ liệu từ máy chủ.");
  return response.json();
}
function DataTable({ headers, rows, activeRow }) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          {headers.map((header) => (
            <TableHead key={header}>{header}</TableHead>
          ))}
        </TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((row, i) => (
          <TableRow key={i} className={activeRow === i ? "row-active" : ""}>
            {row.map((v, j) => (
              <TableCell key={j}>{v}</TableCell>
            ))}
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
function History({ data, days, setDays }) {
  const points = data.history.slice(-days);
  return (
    <Card className="history">
      <div className="panelhead">
        <div>
          <h2>Diễn biến giá {data.symbol}</h2>
          <p>
            {data.sources?.history?.startsWith("CoinGecko")
              ? "Thị giá thị trường từ CoinGecko và giá hợp lý tại kỳ định giá"
              : "Thị giá mô phỏng và giá hợp lý tại kỳ định giá"}
          </p>
        </div>
        <div className="segments">
          {[7, 30, 90].map((n) => (
            <button
              key={n}
              aria-pressed={days === n}
              onClick={() => setDays(n)}
            >
              {n} ngày
            </button>
          ))}
        </div>
      </div>
      <div className="legend">
        <span>
          <i />
          Thị giá (USD)
        </span>
        {data.fair != null && (
          <span>
            <i className="dashed" />
            Giá hợp lý hiện tại
          </span>
        )}
      </div>
      <div className="plot">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart
            data={points}
            margin={{ left: 0, right: 16, top: 10, bottom: 0 }}
          >
            <defs>
              <linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#4094fa" stopOpacity=".46" />
                <stop offset="100%" stopColor="#4094fa" stopOpacity=".025" />
              </linearGradient>
            </defs>
            <CartesianGrid
              stroke="#e6ecf2"
              vertical={false}
              strokeDasharray="3 4"
            />
            <XAxis
              dataKey="date"
              tickFormatter={(v) => v.slice(5).split("-").reverse().join("/")}
              minTickGap={38}
              tickMargin={8}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              width={52}
              domain={["auto", "auto"]}
              tickFormatter={(v) => fmt(v, data.price > 100 ? 0 : 1)}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              formatter={(v) => [
                cash(v),
                data.sources?.history?.startsWith("CoinGecko")
                  ? "Thị giá"
                  : "Thị giá mô phỏng",
              ]}
              labelFormatter={(v) => v.split("-").reverse().join("/")}
            />
            {data.fair != null && (
              <ReferenceLine
                y={data.fair}
                ifOverflow="extendDomain"
                stroke="#0a8478"
                strokeDasharray="6 4"
              />
            )}
            <Area
              isAnimationActive={false}
              dataKey="price"
              type="monotone"
              stroke="#1776eb"
              strokeWidth={2.4}
              fill="url(#area)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
function Details({ data, tab, onRefresh, highlightSector }) {
  if (tab === "models")
    return (
      <DataTable
        headers={["Mô hình", "Cơ sở tính", "Trọng số", "Vốn hóa (tỷ USD)"]}
        rows={modelInfo.map(([name, desc], i) => [
          name,
          desc,
          fmt(data.weights[data.sector][i] * 100, 0) + "%",
          data.models[name] == null ? "Thiếu dữ liệu" : fmt(data.models[name]),
        ])}
      />
    );
  if (tab === "sectors") {
    const entries = Object.entries(data.weights);
    const activeIdx = highlightSector
      ? entries.findIndex(([s]) => s === highlightSector)
      : -1;
    return (
      <DataTable
        headers={["Lĩnh vực", "So sánh ngành", "NVT", "DCF"]}
        activeRow={activeIdx}
        rows={entries.map(([s, w]) => [
          s,
          ...w.map((x) => fmt(x * 100, 0) + "%"),
        ])}
      />
    );
  }
  const src = data.sources || {};
  const [badgeLabel] = badgeFor(data);
  return (
    <>
      <div className="source-bar">
        <span>
          Trạng thái: <b>{badgeLabel}</b> · Cập nhật:{" "}
          <b>{formatUpdated(data.updated_at)}</b>
        </span>
        {onRefresh && (
          <button className="refresh-btn" onClick={onRefresh}>
            <RefreshCw size={14} />
            Làm mới dữ liệu
          </button>
        )}
      </div>
      <DataTable
        headers={["Chỉ số", "Giá trị", "Đơn vị", "Nguồn dữ liệu"]}
        rows={[
          [
            "Cung lưu hành",
            fmt(data.supply, 0),
            "triệu " + data.symbol,
            src.supply || "Dữ liệu minh họa",
          ],
          [
            "Doanh thu giao thức mỗi năm",
            fmt(data.revenue, 0),
            "triệu USD",
            src.revenue || "Dữ liệu minh họa",
          ],
          [
            "Giao dịch on-chain mỗi ngày",
            data.volume == null ? "Thiếu dữ liệu" : fmt(data.volume, 0),
            "triệu USD",
            src.volume || (data.volume == null ? "Thiếu dữ liệu" : "Dữ liệu minh họa"),
          ],
          [
            "Tổng giá trị khóa",
            data.tvl == null ? "Thiếu dữ liệu" : fmt(data.tvl),
            "tỷ USD",
            src.tvl || (data.tvl == null ? "Thiếu dữ liệu" : "Dữ liệu minh họa"),
          ],
          [
            "FDV",
            fmt(data.fdv),
            "tỷ USD",
            src.fdv || "Dữ liệu minh họa",
          ],
          [
            "Vốn hóa trước điều chỉnh",
            fmt(data.total),
            "tỷ USD",
            data.total == null ? "Chưa đủ dữ liệu" : "Tổng hợp 3 mô hình",
          ],
          [
            "Vốn hóa sau điều chỉnh",
            fmt(data.adjusted),
            "tỷ USD",
            data.adjusted == null ? "Chưa đủ dữ liệu" : "Sau phạt pha loãng",
          ],
        ]}
      />
    </>
  );
}
function ModelsExplorer({ data }) {
  const [g, setG] = useState(3);
  const [r, setR] = useState(20);
  const [nvtBm, setNvtBm] = useState(60);
  const [ps, setPs] = useState(data.ps);

  useEffect(() => {
    setG(3);
    setR(20);
    setNvtBm(60);
    setPs(data.ps);
  }, [data.symbol, data.ps]);

  function resetDefaults() {
    setG(3);
    setR(20);
    setNvtBm(60);
    setPs(data.ps);
  }

  const mcap = (data.price * data.supply) / 1000;
  const rel = (data.revenue * ps) / 1000;
  const nvt =
    data.volume == null || data.volume <= 0 ? null : (data.volume * nvtBm) / 1000;
  const dcf =
    r > g ? (data.revenue * (1 + g / 100)) / ((r - g) / 100) / 1000 : null;
  const weights = data.weights[data.sector];

  let combined = null,
    adjusted = null,
    simFair = null,
    simSpread = null;
  if (rel != null && nvt != null && dcf != null) {
    combined = weights[0] * rel + weights[1] * nvt + weights[2] * dcf;
    adjusted = combined * (1 - data.penalty);
    simFair = (adjusted * 1000) / data.supply;
    simSpread = (data.price / simFair - 1) * 100;
  }

  const simMeta = spreadMeta(simSpread, simFair);
  const deltaFair =
    simFair != null && data.fair != null && data.fair > 0
      ? (simFair / data.fair - 1) * 100
      : null;

  const bars = [
    ["Vốn hóa thị trường", mcap, "bar-mkt"],
    [
      "So sánh ngành (" + fmt(weights[0] * 100, 0) + "%)",
      rel,
      "bar-rel",
    ],
    ["Mô hình NVT (" + fmt(weights[1] * 100, 0) + "%)", nvt, "bar-nvt"],
    ["Mô hình DCF (" + fmt(weights[2] * 100, 0) + "%)", dcf, "bar-dcf"],
    ["Vốn hóa hợp lý (sau pha loãng)", adjusted, "bar-adj"],
  ];
  const maxVal = Math.max(...bars.map((b) => b[1] || 0), 1);

  return (
    <div className="models-grid">
      <Card className="sub whatif-card">
        <div className="panelhead">
          <div>
            <h2>Mô phỏng giả định (What-if)</h2>
            <p>Điều chỉnh tham số để kiểm tra độ nhạy của giá hợp lý</p>
          </div>
          <button className="refresh-btn" onClick={resetDefaults}>
            Đặt lại mặc định
          </button>
        </div>
        <div className="sliders">
          <label className="slider-row">
            <div>
              <span>Tăng trưởng dài hạn DCF (g)</span>
              <b>{fmt(g, 1)}%</b>
            </div>
            <input
              type="range"
              min="1"
              max="8"
              step="0.5"
              value={g}
              onChange={(e) => setG(parseFloat(e.target.value))}
            />
          </label>
          <label className="slider-row">
            <div>
              <span>Tỷ suất chiết khấu DCF (r)</span>
              <b>{fmt(r, 1)}%</b>
            </div>
            <input
              type="range"
              min="12"
              max="30"
              step="1"
              value={r}
              onChange={(e) => setR(parseFloat(e.target.value))}
            />
          </label>
          <label className="slider-row">
            <div>
              <span>Mốc tham chiếu NVT</span>
              <b>{nvtBm}</b>
            </div>
            <input
              type="range"
              min="55"
              max="65"
              step="1"
              value={nvtBm}
              onChange={(e) => setNvtBm(parseFloat(e.target.value))}
            />
          </label>
          <label className="slider-row">
            <div>
              <span>Bội số P/S ngành (giả định)</span>
              <b>{ps}</b>
            </div>
            <input
              type="range"
              min="10"
              max="35"
              step="1"
              value={ps}
              onChange={(e) => setPs(parseFloat(e.target.value))}
            />
          </label>
        </div>
        <div className="whatif-kpis">
          <div className="mini-kpi">
            <span>Giá hợp lý (mô phỏng)</span>
            <strong>{cash(simFair)}</strong>
            <small>
              {deltaFair == null
                ? "Chưa đủ dữ liệu gộp"
                : Math.abs(deltaFair) < 0.05
                  ? "Đang ở mức mặc định"
                  : "So với mặc định: " +
                    (deltaFair > 0 ? "+" : "") +
                    fmt(deltaFair, 1) +
                    "%"}
            </small>
          </div>
          <div className="mini-kpi">
            <span>Chênh lệch giá (mô phỏng)</span>
            <strong className={"tone-" + simMeta.tone}>{simMeta.text}</strong>
            <small>{simMeta.label}</small>
          </div>
        </div>
      </Card>

      <Card className="sub chart-card">
        <div className="panelhead">
          <div>
            <h2>So sánh vốn hóa các mô hình (tỷ USD)</h2>
            <p>
              Đối chiếu vốn hóa thị trường với 3 mô hình và vốn hóa hợp lý sau
              pha loãng
            </p>
          </div>
          <span className="pill-tag">
            {data.name} · {data.sector}
          </span>
        </div>
        {data.models.NVT == null && (
          <p role="status" className="notice">
            Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và Spread chưa có.
          </p>
        )}
        <div className="bar-list">
          {bars.map(([label, val, cls]) => {
            const pct = val == null ? 0 : Math.max(2, (val / maxVal) * 100);
            return (
              <div className="bar-item" key={label}>
                <div className="bar-head">
                  <span>{label}</span>
                  <b className={val == null ? "muted" : ""}>
                    {val == null ? "Thiếu dữ liệu" : fmt(val) + " tỷ USD"}
                  </b>
                </div>
                <div className="bar-track">
                  <div
                    className={"bar-fill " + cls}
                    style={{ width: pct + "%" }}
                  />
                </div>
              </div>
            );
          })}
        </div>
        <p className="formula-foot">
          Tham số đang áp dụng: g = {fmt(g, 1)}%, r = {fmt(r, 1)}%, NVT ={" "}
          {nvtBm}, P/S = {ps} · Phạt pha loãng: {fmt(data.penalty * 100, 1)}%
        </p>
      </Card>
    </div>
  );
}
function SectorsPage({
  data,
  summary,
  summaryLoading,
  onSelectToken,
  onOpenOverview,
}) {
  const [sectorFilter, setSectorFilter] = useState("ALL");
  const [sortBy, setSortBy] = useState("default");

  const list = Array.isArray(summary) ? summary : [];
  const filtered =
    sectorFilter === "ALL"
      ? list
      : list.filter((item) => item.sector === sectorFilter);
  const sorted =
    sortBy === "asc"
      ? [...filtered].sort((a, b) => (a.spread ?? 9999) - (b.spread ?? 9999))
      : sortBy === "desc"
        ? [...filtered].sort(
            (a, b) => (b.spread ?? -9999) - (a.spread ?? -9999),
          )
        : filtered;

  return (
    <>
      <Card className="sub">
        <div className="panelhead">
          <div>
            <h2>Đối chiếu tổng hợp 4 token theo lĩnh vực</h2>
            <p>
              Chọn một dòng để tô sáng trọng số ngành bên dưới hoặc mở trang
              Tổng quan
            </p>
          </div>
          <div className="controls-row">
            <select
              aria-label="Lọc theo lĩnh vực"
              className="ctrl-select"
              value={sectorFilter}
              onChange={(e) => setSectorFilter(e.target.value)}
            >
              <option value="ALL">Tất cả lĩnh vực</option>
              {Object.keys(data.weights).map((sec) => (
                <option key={sec} value={sec}>
                  {sec}
                </option>
              ))}
            </select>
            <select
              aria-label="Sắp xếp theo Spread"
              className="ctrl-select"
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
            >
              <option value="default">Sắp xếp: Mặc định</option>
              <option value="asc">Spread: Thấp → Cao</option>
              <option value="desc">Spread: Cao → Thấp</option>
            </select>
          </div>
        </div>
        {summaryLoading && !list.length ? (
          <p role="status">Đang tải bảng đối chiếu 4 token…</p>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Token</TableHead>
                <TableHead>Lĩnh vực</TableHead>
                <TableHead>Thị giá</TableHead>
                <TableHead>Giá hợp lý</TableHead>
                <TableHead>Phạt pha loãng</TableHead>
                <TableHead>Chênh lệch</TableHead>
                <TableHead>Nhãn đánh giá</TableHead>
                <TableHead></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {sorted.map((item) => {
                const sm = spreadMeta(item.spread, item.fair);
                return (
                  <TableRow
                    key={item.symbol}
                    className={
                      "clickable-row " +
                      (item.symbol === data.symbol ? "row-active" : "")
                    }
                    onClick={() => onSelectToken(item.symbol)}
                  >
                    <TableCell>
                      <span className="token-cell">
                        <img
                          src={
                            "/tokens/" + item.symbol.toLowerCase() + ".svg"
                          }
                          alt=""
                        />
                        <b>{item.name}</b>
                        <small>{item.symbol}</small>
                      </span>
                    </TableCell>
                    <TableCell>{item.sector}</TableCell>
                    <TableCell>{cash(item.price)}</TableCell>
                    <TableCell>{cash(item.fair)}</TableCell>
                    <TableCell>{fmt(item.penalty * 100, 1)}%</TableCell>
                    <TableCell>
                      <b className={"tone-" + sm.tone}>{sm.text}</b>
                    </TableCell>
                    <TableCell>
                      <SpreadPill spread={item.spread} fair={item.fair} />
                    </TableCell>
                    <TableCell>
                      <button
                        className="row-link"
                        onClick={(e) => {
                          e.stopPropagation();
                          onOpenOverview(item.symbol);
                        }}
                      >
                        Xem <ArrowUpRight size={14} />
                      </button>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        )}
      </Card>

      <Card className="sub">
        <div className="panelhead">
          <div>
            <h2>Ma trận trọng số 4 lĩnh vực</h2>
            <p>Tổng tỷ trọng ba mô hình của mỗi lĩnh vực luôn bằng 100%</p>
          </div>
          <span className="pill-tag">
            Đang chọn: {data.sector} ({data.symbol})
          </span>
        </div>
        <Details data={data} tab="sectors" highlightSector={data.sector} />
      </Card>
    </>
  );
}
function WatchPage({
  tokens,
  watch,
  summary,
  summaryLoading,
  onToggleSymbol,
  onOpenOverview,
}) {
  const bySymbol = Object.fromEntries(
    (Array.isArray(summary) ? summary : []).map((x) => [x.symbol, x]),
  );
  const watchedTokens = tokens.filter((t) => watch.includes(t.symbol));
  const pricedCount = watchedTokens.filter(
    (t) => bySymbol[t.symbol]?.fair != null,
  ).length;

  return (
    <Card className="sub">
      <div className="panelhead">
        <div>
          <h2>Danh sách theo dõi</h2>
          <p>
            Đang theo dõi {watchedTokens.length}/{tokens.length} token
            {summary ? " · Đủ giá hợp lý: " + pricedCount : ""}
          </p>
        </div>
      </div>

      <div className="quick-watch">
        <span>Bật / tắt nhanh:</span>
        <div>
          {tokens.map((t) => {
            const on = watch.includes(t.symbol);
            return (
              <button
                key={t.symbol}
                className={"quick-pill " + (on ? "on" : "")}
                aria-pressed={on}
                onClick={() => onToggleSymbol(t.symbol)}
              >
                {on ? "✓ " : "+ "}
                {t.symbol}
              </button>
            );
          })}
        </div>
      </div>

      {!watchedTokens.length ? (
        <p>Chọn “Theo dõi” để lưu token trên trình duyệt này.</p>
      ) : (
        <div className="watch-cards">
          {watchedTokens.map((t) => {
            const item = bySymbol[t.symbol];
            const sm = item
              ? spreadMeta(item.spread, item.fair)
              : { text: "…", label: "Đang tải…", tone: "missing" };
            return (
              <div key={t.symbol} className="watch-card">
                <div className="watch-card-left">
                  <div className="token-cell">
                    <img
                      src={"/tokens/" + t.symbol.toLowerCase() + ".svg"}
                      alt=""
                    />
                    <b>{t.name}</b>
                    <small>{t.symbol}</small>
                    <span className="pill-tag">{t.sector}</span>
                  </div>
                  <div className="watch-badge-wrap">
                    {item ? (
                      <SpreadPill spread={item.spread} fair={item.fair} />
                    ) : (
                      <span className="muted">
                        {summaryLoading ? "Đang tải chỉ số…" : "—"}
                      </span>
                    )}
                  </div>
                </div>
                <div className="watch-card-metrics">
                  <div>
                    <span>Thị giá</span>
                    <b>{item ? cash(item.price) : "—"}</b>
                  </div>
                  <div>
                    <span>Giá hợp lý</span>
                    <b>{item ? cash(item.fair) : "—"}</b>
                  </div>
                  <div>
                    <span>Spread</span>
                    <b className={"tone-" + sm.tone}>{sm.text}</b>
                  </div>
                </div>
                <div className="watch-card-actions">
                  <button
                    className="refresh-btn"
                    onClick={() => onOpenOverview(t.symbol)}
                  >
                    Tổng quan <ArrowUpRight size={14} />
                  </button>
                  <button
                    className="unwatch-btn"
                    onClick={() => onToggleSymbol(t.symbol)}
                  >
                    Bỏ theo dõi
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </Card>
  );
}
function App() {
  const [tokens, setTokens] = useState([]),
    [symbol, setSymbol] = useState("UNI"),
    [data, setData] = useState(null);
  const [page, setPage] = useState("overview"),
    [tab, setTab] = useState("models"),
    [days, setDays] = useState(30);
  const [pick, setPick] = useState(false),
    [query, setQuery] = useState(""),
    [sidebar, setSidebar] = useState(() => window.innerWidth > 760);
  const [error, setError] = useState(""),
    [retry, setRetry] = useState(0);
  const [summary, setSummary] = useState(null),
    [summaryLoading, setSummaryLoading] = useState(false);
  const refreshNextRef = useRef(false);
  const [watch, setWatch] = useState(() => {
    try {
      const w = JSON.parse(localStorage.getItem("br-watch"));
      return Array.isArray(w) ? w : [];
    } catch {
      return [];
    }
  });
  useEffect(() => {
    const controller = new AbortController();
    setError("");
    setData(null);
    const shouldRefresh = refreshNextRef.current;
    refreshNextRef.current = false;
    const detailUrl =
      "/api/tokens/" + symbol + (shouldRefresh ? "?refresh=true" : "");
    Promise.all([
      read("/api/tokens", controller.signal),
      read(detailUrl, controller.signal),
    ])
      .then(([list, detail]) => {
        setTokens(list);
        setData(detail);
      })
      .catch((e) => {
        if (!controller.signal.aborted) setError(e.message);
      });
    return () => controller.abort();
  }, [symbol, retry]);
  useEffect(() => {
    if (page !== "sectors" && page !== "watch") return;
    if (summary && retry === 0) return;
    const controller = new AbortController();
    setSummaryLoading(true);
    read("/api/summary", controller.signal)
      .then((items) => setSummary(items))
      .catch(() => {})
      .finally(() => {
        if (!controller.signal.aborted) setSummaryLoading(false);
      });
    return () => controller.abort();
  }, [page, retry]);
  function refreshLive() {
    refreshNextRef.current = true;
    setSummary(null);
    setRetry((n) => n + 1);
  }
  useEffect(() => {
    if (!pick) return;
    const close = (e) => {
      if (e.key === "Escape") setPick(false);
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, [pick]);
  function openPicker() {
    setQuery("");
    setPick(true);
  }
  function select(s) {
    setSymbol(s);
    setPick(false);
    if (page === "watch") setPage("overview");
    if (window.innerWidth <= 760) setSidebar(false);
  }
  function openOverview(s) {
    setSymbol(s);
    setPage("overview");
    if (window.innerWidth <= 760) setSidebar(false);
  }
  function navigate(p) {
    setPage(p);
    if (window.innerWidth <= 760) setSidebar(false);
  }
  function toggleWatchSymbol(target) {
    const next = watch.includes(target)
      ? watch.filter((s) => s !== target)
      : [...watch, target];
    setWatch(next);
    try {
      localStorage.setItem("br-watch", JSON.stringify(next));
    } catch {}
  }
  function toggleWatch() {
    toggleWatchSymbol(symbol);
  }
  const title = pages.find((p) => p[0] === page)[1];
  const spread = data?.fair == null ? null : data.spread;
  const metrics = data && [
    ["Giá thị trường", cash(data.price), "Giá mỗi " + symbol, CircleDollarSign],
    ["Giá hợp lý", cash(data.fair), data.fair == null ? "Chưa đủ dữ liệu" : "Sau điều chỉnh pha loãng", Activity],
    [
      "Chênh lệch giá",
      spread == null
        ? "—"
        : (spread > 0 ? "+" : "") + fmt(spread, 1) + "%",
      spread == null
        ? "Chưa đủ dữ liệu"
        : spread > 50
          ? "Cao hơn nhiều so với vùng ước tính"
          : spread > 20
            ? "Cao hơn vùng giá ước tính"
            : spread < -20
              ? "Thấp hơn vùng giá ước tính"
              : "Trong vùng giá ước tính",
      TrendingUp,
    ],
    [
      "Hệ số pha loãng",
      fmt(data.penalty * 100, 1) + "%",
      "FDV gấp " +
        fmt(data.fdv / ((data.price * data.supply) / 1000)) +
        " lần vốn hóa thị trường",
      Layers3,
    ],
  ];
  return (
    <div className={"shell " + (sidebar ? "open" : "")}>
      {sidebar && (
        <>
          <button
            className="scrim"
            aria-label="Đóng điều hướng"
            onClick={() => setSidebar(false)}
          />
          <aside>
            <div className="brand">
              <span>R</span>Blockchain-R
            </div>
            <button className="search-action" onClick={openPicker}>
              <Search size={17} />
              Tìm token
            </button>
            <nav>
              {pages.map(([id, label, Icon]) => (
                <button
                  key={id}
                  className={id === page ? "active" : ""}
                  onClick={() => navigate(id)}
                >
                  <Icon size={18} />
                  {label}
                </button>
              ))}
            </nav>
            <div className="side-label">TÀI SẢN</div>
            {tokens.map((t) => (
              <button
                key={t.symbol}
                className={
                  "token-link " + (symbol === t.symbol ? "chosen" : "")
                }
                onClick={() => select(t.symbol)}
              >
                <img src={"/tokens/" + t.symbol.toLowerCase() + ".svg"} />
                {t.name}
                <small>{t.symbol}</small>
              </button>
            ))}
          </aside>
        </>
      )}
      <main>
        <header>
          <button
            aria-label="Ẩn hiện thanh bên"
            onClick={() => setSidebar(!sidebar)}
          >
            <PanelLeft size={19} />
          </button>
          <span className="separator" />
          Phân tích tài sản{" "}
          <span className={"demo " + badgeFor(data)[1]}>
            {badgeFor(data)[0]}
          </span>
        </header>
        <section className="content">
          {error ? (
            <div role="alert">
              {error}{" "}
              <button onClick={() => setRetry(retry + 1)}>Thử lại</button>
            </div>
          ) : !data ? (
            <p role="status">Đang tải dữ liệu…</p>
          ) : (
            <>
              <div className="heading">
                <div>
                  <p className="eyebrow">{title}</p>
                  <button className="picker" onClick={openPicker}>
                    <img src={"/tokens/" + symbol.toLowerCase() + ".svg"} />
                    <h1>{data.name}</h1>
                    <b>{symbol}</b>
                    <ChevronDown size={18} />
                  </button>
                  <p className="meta">
                    Ethereum <span> / </span> {data.sector}
                  </p>
                </div>
                <button
                  className="watchbtn"
                  aria-pressed={watch.includes(symbol)}
                  onClick={toggleWatch}
                >
                  {watch.includes(symbol) ? (
                    <Check size={16} />
                  ) : (
                    <Bookmark size={16} />
                  )}{" "}
                  {watch.includes(symbol) ? "Đang theo dõi" : "Theo dõi"}
                </button>
              </div>
              {page === "overview" ? (
                <>
                  <div className="metrics">
                    {metrics.map(([label, value, note, Icon]) => (
                      <Card className="metric" key={label}>
                        <div>
                          {label}
                          <Icon size={17} />
                        </div>
                        <strong>{value}</strong>
                        <small>{note}</small>
                      </Card>
                    ))}
                  </div>
                  {data.models.NVT == null && (
                    <p role="status" className="notice">
                      Thiếu khối lượng on-chain để tính NVT. Giá hợp lý và
                      Spread chưa có.
                    </p>
                  )}
                  <History data={data} days={days} setDays={setDays} />
                  <section className="details">
                    <div className="segments">
                      {[
                        ["models", "Mô hình định giá"],
                        ["inputs", "Dữ liệu đầu vào"],
                        ["sectors", "Trọng số ngành"],
                      ].map(([id, name]) => (
                        <button
                          aria-pressed={tab === id}
                          key={id}
                          onClick={() => setTab(id)}
                        >
                          {name}
                        </button>
                      ))}
                    </div>
                    <Details data={data} tab={tab} onRefresh={refreshLive} />
                  </section>
                </>
              ) : page === "watch" ? (
                <WatchPage
                  tokens={tokens}
                  watch={watch}
                  summary={summary}
                  summaryLoading={summaryLoading}
                  onToggleSymbol={toggleWatchSymbol}
                  onOpenOverview={openOverview}
                />
              ) : page === "sectors" ? (
                <SectorsPage
                  data={data}
                  summary={summary}
                  summaryLoading={summaryLoading}
                  onSelectToken={(s) => setSymbol(s)}
                  onOpenOverview={openOverview}
                />
              ) : page === "models" ? (
                <>
                  <Card className="sub">
                    <h2>{title}</h2>
                    <Details data={data} tab="models" onRefresh={refreshLive} />
                  </Card>
                  <ModelsExplorer data={data} />
                </>
              ) : (
                <Card className="sub">
                  <h2>{title}</h2>
                  <Details data={data} tab={page} onRefresh={refreshLive} />
                </Card>
              )}
            </>
          )}
        </section>
      </main>
      {pick && (
        <div className="overlay" onClick={() => setPick(false)}>
          <section
            className="dialog"
            role="dialog"
            aria-modal="true"
            aria-label="Chọn token"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="panelhead">
              <h2>Chọn token</h2>
              <button aria-label="Đóng" onClick={() => setPick(false)}>
                <X size={18} />
              </button>
            </div>
            <Input
              autoFocus
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Tìm theo tên hoặc ký hiệu"
            />
            {tokens
              .filter((t) =>
                (t.name + " " + t.symbol)
                  .toLowerCase()
                  .includes(query.trim().toLowerCase()),
              )
              .map((t) => (
                <button
                  className="watchrow"
                  key={t.symbol}
                  onClick={() => select(t.symbol)}
                >
                  {t.name}
                  <small>{t.symbol}</small>
                </button>
              ))}
            {!tokens.some((t) =>
              (t.name + " " + t.symbol)
                .toLowerCase()
                .includes(query.trim().toLowerCase()),
            ) && <p>Không tìm thấy token.</p>}
          </section>
        </div>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")).render(<App />);
