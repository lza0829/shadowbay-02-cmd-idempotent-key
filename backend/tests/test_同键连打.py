"""同键连打两枪：廊行复用口径下，令号集合必须重合、廊行零增量、补投水位不上涨。"""


def test_在线带键首枪开一廊行(客户端):
    r = 客户端.post("/演示/幂等在线")
    assert r.status_code == 200
    体 = r.json()
    首 = 体["首枪"]
    assert 首["复用"] is False
    assert 首["廊行增量"] == 1
    assert 首["补投增量"] == 0
    assert 首["廊令号集合"] == [首["令号"]]
    assert 体["核对"]["valid"] is True


def test_同键网关重试复用零增量(客户端):
    客户端.post("/演示/幂等在线").raise_for_status()
    首次 = 客户端.get("/指令幂等核对").json()["项"][0]["索引令号"]
    水位前 = 客户端.get("/指令幂等核对").json()["项"][0]["补投水位"]
    r = 客户端.post("/演示/幂等网关重试")
    assert r.status_code == 200
    重 = r.json()["重试"]
    assert 重["复用"] is True
    assert 重["令号"] == 首次
    assert 重["廊行增量"] == 0
    assert 重["补投增量"] == 0
    核对 = r.json()["核对"]
    assert 核对["廊令号集合"] == [首次]
    assert 核对["valid"] is True
    assert 核对["补投水位"] == 水位前


def test_同键两枪令号集合重合且水位不涨(客户端):
    客户端.post("/演示/幂等在线").raise_for_status()
    一 = 客户端.get("/指令幂等核对").json()["项"][0]
    客户端.post("/演示/幂等网关重试").raise_for_status()
    客户端.post("/演示/幂等人工重发").raise_for_status()
    二 = 客户端.get("/指令幂等核对").json()["项"][0]
    assert set(一["廊令号集合"]) == set(二["廊令号集合"])
    assert len(二["廊令号集合"]) == 1
    assert 二["补投增量"] == 一["补投增量"]
    assert 二["补投水位"] == 一["补投水位"]


def test_离线积压带键再打不涨补投条(客户端):
    r = 客户端.post("/演示/幂等离线").json()
    assert r["首枪"]["补投增量"] == 1
    assert r["再打"]["复用"] is True
    assert r["再打"]["廊行增量"] == 0
    assert r["再打"]["补投增量"] == 0
    核 = r["核对"]
    assert 核["补投增量"] == 1
    assert 核["补投水位"] == 0  # 重连补投后已清零
    assert 核["valid"] is True


def test_断线补投页不凭空积压(客户端):
    客户端.post("/演示/幂等离线").raise_for_status()
    条们 = 客户端.get("/补投条").json()
    键条 = [t for t in 条们 if t["令号"] == 客户端.get("/指令幂等核对").json()["项"][0]["索引令号"]]
    assert len(键条) == 1
    assert all(t["状态"] == "已补" for t in 键条)
