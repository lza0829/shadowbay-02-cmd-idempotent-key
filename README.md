# 影湾 Shadowbay

系统与底层 · IoT 开发底座。

- 前端 http://127.0.0.1:7100
- 接口 http://127.0.0.1:12100

```powershell
docker compose up -d --build
```

本机开发：

```powershell
# 后端
cd backend
pip install -r requirements.txt
$env:预置目录 = (Resolve-Path ..\fixtures)
uvicorn app.main:app --reload --port 12100

# 前端
cd frontend
npm install
npm run dev
```

## 指令幂等键（口径：廊行复用）

网关抖动会把同一业务令号键连打两枪。下发带 `令号键` 时：

- 命中已有键 → 回首次廊令号与状态，**廊行与补投水位零增量**；
- 首次见键 → 新开廊行（必要时同事务开补投条）并写 `令号键索引`，同票成败；
- 缺键/空键 → 普通廊行，不碰索引（无键对照）；
- 同键并发撞车 → 409 失败闭，绝不另开双胞胎在途；
- 凭证轮换不清键索引；`对影验` 在网关重试下不变红。

核对口 `GET /指令幂等核对?令号键=` 回令号键、廊令号集合、廊行增量、补投增量、`valid`；
`GET /指令廊?令号键=` 按键过滤，廊行展示 `令号键`。

自动化（同键连打 / 无键对照 / 同键并发撞车）：

```powershell
cd backend
pip install pytest httpx
python -m pytest tests -q
```

演示夹具：`预置幂等在线`、`预置幂等网关重试`、`预置幂等人工重发`、`预置幂等离线`、
`预置幂等并发`（网关重试与人工重发分文件）。
