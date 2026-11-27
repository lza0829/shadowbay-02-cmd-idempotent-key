import React, { useEffect, useState } from "react";
import { get, post } from "../api.js";

export default function 指令廊() {
  const [rows, setRows] = useState([]);
  const [last, setLast] = useState(null);
  const [键滤, set键滤] = useState("");
  const 刷 = () =>
    get(键滤 ? `/指令廊?令号键=${encodeURIComponent(键滤)}` : "/指令廊").then(setRows);
  useEffect(() => {
    刷();
  }, [键滤]);
  return (
    <div>
      <h2 className="题">指令廊</h2>
      <p className="述">
        在线直达为送达；离线入在途并进补投条；指纹不符即拒令。带令号键的请求按「廊行复用」口径：
        命中已有键直接回首次廊令号，廊行与补投水位零增量。
      </p>
      <div className="行">
        <button
          className="主钮"
          onClick={() =>
            post("/演示/幂等在线").then((x) => {
              setLast(x.首枪);
              刷();
            })
          }
        >
          带键下发（首枪）
        </button>
        <button
          className="铜钮"
          onClick={() =>
            post("/演示/幂等网关重试").then((x) => {
              setLast(x.重试);
              刷();
            })
          }
        >
          网关重试同键
        </button>
        <button
          className="铜钮"
          onClick={() =>
            post("/演示/幂等人工重发").then((x) => {
              setLast(x.重发);
              刷();
            })
          }
        >
          人工重发同键
        </button>
        <button
          onClick={() => post("/演示/下发").then((x) => { setLast(x); 刷(); })}
        >
          推演示令
        </button>
        <input
          placeholder="按令号键过滤"
          value={键滤}
          onChange={(e) => set键滤(e.target.value)}
          style={{ padding: "0.45rem 0.6rem", background: "#1c2129", border: "1px solid #2c3430", color: "inherit" }}
        />
        <button onClick={刷}>刷新</button>
        {last && (
          <span className="讯">
            {last.复用 ? "复用" : "新开"} {last.令号} · {last.状态} · 廊行+{last.廊行增量} 补投+
            {last.补投增量}
          </span>
        )}
      </div>
      <table>
        <thead>
          <tr>
            <th>令号</th>
            <th>令号键</th>
            <th>设备</th>
            <th>动作</th>
            <th>状态</th>
            <th>指纹</th>
            <th>说明</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.令号}>
              <td>{r.令号}</td>
              <td className={r.令号键 ? "好" : "淡"}>{r.令号键 || "—"}</td>
              <td>{r.设备键}</td>
              <td>{r.动作}</td>
              <td className={r.状态 === "拒令" ? "坏" : r.状态 === "送达" ? "好" : "淡"}>{r.状态}</td>
              <td className="淡">{r.凭证指纹}</td>
              <td className="淡">{r.说明}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
