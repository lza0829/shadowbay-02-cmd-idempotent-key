import React, { useEffect, useState } from "react";
import { get, post } from "../api.js";

const DEV = "dev-bay-01";

export default function 断线补投() {
  const [rows, setRows] = useState([]);
  const [核对, set核对] = useState([]);
  const [last, setLast] = useState(null);
  const [msg, setMsg] = useState("");
  const 刷 = async () => {
    const [补, 核] = await Promise.all([get("/补投条"), get("/指令幂等核对")]);
    setRows(补);
    set核对(核.项);
  };
  useEffect(() => {
    刷().catch((e) => setMsg(String(e)));
  }, []);
  return (
    <div>
      <h2 className="题">断线补投</h2>
      <p className="述">
        离线时带键下发按序积压；同键再打复用首次廊令，补投条不跟着虚高。重连后逐条补投并闭环为送达。
        廊令号集合与补投水位同屏可对。
      </p>
      <div className="行">
        <button
          className="铜钮"
          onClick={() =>
            post("/设备册/断线", { 设备键: DEV })
              .then(() => setMsg("已断线"))
              .catch((e) => setMsg(String(e)))
          }
        >
          模拟断线
        </button>
        <button
          className="主钮"
          onClick={() =>
            post("/演示/幂等离线")
              .then((x) => {
                setLast(x);
                setMsg(`首枪 ${x.首枪.令号} · 再打复用 ${x.再打.复用}`);
                刷();
              })
              .catch((e) => setMsg(String(e)))
          }
        >
          离线带键下发 + 同键再打
        </button>
        <button
          onClick={() =>
            post("/设备册/重连补投", { 设备键: DEV })
              .then((x) => {
                setMsg(`补投 ${x.补投数} 条`);
                刷();
              })
              .catch((e) => setMsg(String(e)))
          }
        >
          重连并补投
        </button>
        <button onClick={() => 刷().catch((e) => setMsg(String(e)))}>刷新</button>
        {msg && <span className="讯">{msg}</span>}
      </div>

      <div className="对账双栏">
        <section className="影栏">
          <div className="影眉">廊令号集合 · 按令号键</div>
          <div className="影体">
            {核对.length === 0
              ? "尚无带键指令"
              : 核对.map((k) => (
                  <div key={k.令号键}>
                    <span className="好">{k.令号键}</span>
                    {" → "}
                    {k.廊令号集合.join(", ")}
                    <span className="淡">
                      {" "}
                      廊行+{k.廊行增量} 补投+{k.补投增量} {k.valid ? "✓" : "✗"}
                    </span>
                  </div>
                ))}
          </div>
        </section>
        <section className="影栏 上报">
          <div className="影眉">补投水位 · 该设备积压</div>
          <div className="影体">
            {核对.length === 0
              ? "—"
              : 核对.map((k) => (
                  <div key={k.令号键}>
                    {k.补投水位} 条
                    {k.补投水位 === 0 ? <span className="好"> · 未虚高</span> : <span className="坏"> · 尚积压</span>}
                  </div>
                ))}
          </div>
        </section>
      </div>

      {last && (
        <p className="讯">
          首枪廊行+{last.首枪.廊行增量} 补投+{last.首枪.补投增量}；再打复用={String(last.再打.复用)} 廊行+
          {last.再打.廊行增量} 补投+{last.再打.补投增量}
        </p>
      )}

      <table>
        <thead>
          <tr>
            <th>条号</th>
            <th>序</th>
            <th>令号</th>
            <th>状态</th>
            <th>入条</th>
            <th>补投</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.条号}>
              <td>{r.条号}</td>
              <td>{r.序}</td>
              <td>{r.令号}</td>
              <td className={r.状态 === "已补" ? "好" : "淡"}>{r.状态}</td>
              <td className="淡">{r.入条时}</td>
              <td className="淡">{r.补投时 || "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
