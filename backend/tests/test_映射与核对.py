"""映射可核、凭证轮换不清索引、对影验在复用口径下不变红、廊详情展示令号键。"""


def test_键到廊令映射可核(客户端):
    客户端.post("/演示/幂等在线").raise_for_status()
    核对 = 客户端.get("/指令幂等核对").json()
    项 = 核对["项"][0]
    assert 核对["口径"] == "廊行复用"
    assert 项["令号键"] == "biz-sync-shadow-01"
    assert 项["廊令号集合"] == [项["索引令号"]]
    assert 项["valid"] is True
    索引 = 客户端.get("/令号键索引").json()
    assert 索引[0]["令号"] == 项["索引令号"]


def test_凭证轮换不清键索引(客户端):
    客户端.post("/演示/幂等在线").raise_for_status()
    前 = 客户端.get("/令号键索引").json()
    客户端.post("/凭证轮/轮换", json={"设备键": "dev-bay-01", "新指纹": "fp-rotated-01"}).raise_for_status()
    后 = 客户端.get("/令号键索引").json()
    assert len(后) == len(前) == 1
    assert 后[0]["令号键"] == 前[0]["令号键"]
    # 换证后同键重试仍复用首次廊令。
    重 = 客户端.post("/演示/幂等网关重试").json()["重试"]
    assert 重["复用"] is True
    assert 重["令号"] == 前[0]["令号"]


def test_对影验在网关重试下不变红(客户端):
    客户端.post("/演示/对影闭环").raise_for_status()
    客户端.post("/演示/幂等在线").raise_for_status()
    # 网关重试打两枪：不得留下在途/积压，对影验仍须通过。
    客户端.post("/演示/幂等网关重试").raise_for_status()
    客户端.post("/演示/幂等网关重试").raise_for_status()
    验 = 客户端.get("/对影验").json()
    assert all(x["通过"] for x in 验)


def test_指令廊可按令号键过滤且展示键(客户端):
    客户端.post("/演示/幂等在线").raise_for_status()
    全 = 客户端.get("/指令廊").json()
    assert any(x["令号键"] == "biz-sync-shadow-01" for x in 全)
    键行 = 客户端.get("/指令廊", params={"令号键": "biz-sync-shadow-01"}).json()
    assert len(键行) == 1
    assert 键行[0]["令号键"] == "biz-sync-shadow-01"
    无键行 = 客户端.get("/指令廊", params={"令号键": "不存在"}).json()
    assert 无键行 == []


def test_核对口同时返回令号集合与补投水位(客户端):
    客户端.post("/演示/幂等离线").raise_for_status()
    项 = 客户端.get("/指令幂等核对").json()["项"][0]
    for 字段 in ("令号键", "廊令号集合", "廊行增量", "补投增量", "valid", "补投水位"):
        assert 字段 in 项
