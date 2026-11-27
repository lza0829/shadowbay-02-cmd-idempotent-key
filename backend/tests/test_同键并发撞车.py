"""同键并发撞车：多线程同刻同键 → 仅一枪开廊行，其余失败闭（409）。"""


def test_并发撞车只开一条廊行(客户端):
    r = 客户端.post("/演示/幂等并发")
    assert r.status_code == 200
    体 = r.json()
    assert 体["并发数"] == 4
    assert 体["成功"] >= 1
    assert 体["成功"] + 体["撞车失败闭"] == 体["并发数"]
    assert 体["廊行数"] == 1
    assert len(体["令号集合"]) == 1
    败 = 体["失败明细"]
    assert 败
    assert all(x["状态码"] == 409 for x in 败)
    assert 体["核对"]["valid"] is True


def test_并发撞车失败闭不新增补投(客户端):
    体 = 客户端.post("/演示/幂等并发").json()
    assert 体["核对"]["补投增量"] == 0
    assert 体["核对"]["补投水位"] == 0
    assert 客户端.get("/补投条").json() == []


def test_并发后重打仍复用同一廊令(客户端):
    首 = 客户端.post("/演示/幂等并发").json()["令号集合"][0]
    再 = 客户端.post("/演示/幂等并发").json()
    assert 再["令号集合"] == [首]
    assert 再["廊行数"] == 1
