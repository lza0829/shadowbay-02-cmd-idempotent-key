"""无键对照：同一动作两次不带键，必须走普通廊行 —— 两条独立廊行、零索引。"""


def test_无键两枪各开廊行且不建索引(客户端):
    r = 客户端.post("/演示/幂等无键对照").json()
    assert r["廊行数"] == 2
    assert r["索引行数"] == 0
    assert len(set(r["令号集合"])) == 2
    assert r["第一枪"]["令号"] != r["第二枪"]["令号"]


def test_无键不下令号键列(客户端):
    客户端.post("/演示/幂等无键对照").raise_for_status()
    廊 = 客户端.get("/指令廊").json()
    无键行 = [x for x in 廊 if x["动作"] == "无键对照"]
    assert 无键行
    assert all(x["令号键"] == "" for x in 无键行)


def test_无键对照不污染键索引核对(客户端):
    客户端.post("/演示/幂等无键对照").raise_for_status()
    assert 客户端.get("/指令幂等核对").json()["项"] == []


def test_缺键请求不得复用带键索引(客户端):
    """带键首枪建索引后，无键同动作仍须新开廊行。"""
    客户端.post("/演示/幂等在线").raise_for_status()
    前 = len(客户端.get("/指令廊").json())
    客户端.post("/演示/幂等无键对照").raise_for_status()
    后 = len(客户端.get("/指令廊").json())
    assert 后 - 前 == 2


def test_空白键按无键处理(客户端):
    """空串/纯空白键不得走幂等捷径，也不得建索引。"""
    客户端.post("/演示/入册").raise_for_status()
    for 键 in ("", "   "):
        客户端.post(
            "/指令廊/下发",
            json={"设备键": "dev-bay-01", "动作": "空白键", "载荷": {}, "令号键": 键},
        ).raise_for_status()
    廊 = [x for x in 客户端.get("/指令廊").json() if x["动作"] == "空白键"]
    assert len(廊) == 2
    assert all(x["令号键"] == "" for x in 廊)
    assert 客户端.get("/令号键索引").json() == []

