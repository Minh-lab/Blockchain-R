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
function DataTable({ headers, rows }) {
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
          <TableRow key={i}>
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
function Details({ data, tab, onRefresh }) {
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
  if (tab === "sectors")
    return (
      <DataTable
        headers={["Lĩnh vực", "So sánh ngành", "NVT", "DCF"]}
        rows={Object.entries(data.weights).map(([s, w]) => [
          s,
          ...w.map((x) => fmt(x * 100, 0) + "%"),
        ])}
      />
    );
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
  function refreshLive() {
    refreshNextRef.current = true;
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
  function navigate(p) {
    setPage(p);
    if (window.innerWidth <= 760) setSidebar(false);
  }
  function toggleWatch() {
    const next = watch.includes(symbol)
      ? watch.filter((s) => s !== symbol)
      : [...watch, symbol];
    setWatch(next);
    try {
      localStorage.setItem("br-watch", JSON.stringify(next));
    } catch {}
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
                <Card className="sub">
                  <h2>{title}</h2>
                  {watch.length ? (
                    tokens
                      .filter((t) => watch.includes(t.symbol))
                      .map((t) => (
                        <button
                          key={t.symbol}
                          className="watchrow"
                          onClick={() => select(t.symbol)}
                        >
                          {t.name} · {t.symbol}
                          <ArrowUpRight size={17} />
                        </button>
                      ))
                  ) : (
                    <p>Chọn “Theo dõi” để lưu token trên trình duyệt này.</p>
                  )}
                </Card>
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
