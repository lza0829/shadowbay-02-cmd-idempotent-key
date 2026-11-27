"""指令幂等键 —— 口径：廊行复用（甲）。

网关抖动会把同一业务令号键连打两枪。本模块把「令号键 → 指令廊令号」钉成一张
物化索引表（令号键索引），并与指令廊行、补投条在同一事务内同票成败：

- 命中已有键：直接回首次廊令号与状态，廊行与补投水位零增量。
- 首次见键：新开一条廊行（在线直达 / 离线积压 / 拒令），必要时同事务开补投条，
  与索引行一起提交；任一写入失败则整体回滚（失败闭）。
- 缺令号键：不触碰索引，走普通廊行（无键对照）。
- 同键并发撞车：进程内在途登记即时判撞，SQLite BEGIN IMMEDIATE + 索引主键兜底；
  撞车一律失败闭（409），绝不另开双胞胎在途。

索引行与指令廊行永不单独提交；凭证轮换只动设备册/凭证轮，不得清索引。
"""

import sqlite3
import threading
from contextlib import contextmanager

口径 = "廊行复用"


class 撞车(Exception):
    """同一令号键并发抢占写权失败 —— 失败闭，不得另开廊行。"""


class 映射破损(Exception):
    """索引指向的廊令缺失或令号集合不唯一 —— 失败闭。"""


_锁 = threading.Lock()
_在途键: set[str] = set()


@contextmanager
def 独占键(令号键: str):
    """进程内在途登记：同键并发撞车立即抛出，不排队、不另开廊行。"""
    with _锁:
        if 令号键 in _在途键:
            raise 撞车(f"令号键 {令号键} 正在另一请求中，撞车失败闭")
        _在途键.add(令号键)
    try:
        yield
    finally:
        with _锁:
            _在途键.discard(令号键)


def 索引行(c, 令号键: str):
    return c.execute("SELECT * FROM 令号键索引 WHERE 令号键=?", (令号键,)).fetchone()


def 廊令号集合(c, 令号键: str) -> list[str]:
    行们 = c.execute(
        "SELECT 令号 FROM 指令廊 WHERE 令号键=? ORDER BY 下发时, 令号", (令号键,)
    ).fetchall()
    return [r["令号"] for r in 行们]


def 键补投条(c, 令号键: str):
    return c.execute(
        "SELECT p.* FROM 补投条 p JOIN 指令廊 g ON g.令号=p.令号 "
        "WHERE g.令号键=? ORDER BY p.设备键, p.序",
        (令号键,),
    ).fetchall()


def 建索引(c, 令号键, 设备键, 令号, 首次状态, ts, 说明="") -> None:
    """在廊行（及可能的补投条）写完之后建索引；基线与索引同事务提交。

    首见前该键名下必无行的前提由调用方以 BEGIN IMMEDIATE 独占写权保证，
    故基线恒为 0：廊行增量 = 该键现有廊行数，补投增量 = 该键现有补投条数。
    """
    try:
        c.execute(
            "INSERT INTO 令号键索引(令号键,设备键,令号,首次状态,建立时,基线廊行,基线补投,说明) "
            "VALUES(?,?,?,?,?,0,0,?)",
            (令号键, 设备键, 令号, 首次状态, ts, 说明),
        )
    except sqlite3.IntegrityError as e:
        raise 撞车(f"令号键 {令号键} 已被并发抢占") from e


def 校映射(c, 索引, 令号键: str):
    """键到廊令映射可核：索引唯一点名、廊令存在、且该键下只此一条廊行。"""
    集合 = 廊令号集合(c, 令号键)
    if len(集合) != 1 or 集合[0] != 索引["令号"]:
        raise 映射破损(f"令号键 {令号键} 索引={索引['令号']} 廊令集合={集合} 不一致")
    廊 = c.execute(
        "SELECT * FROM 指令廊 WHERE 令号=? AND 令号键=?", (索引["令号"], 令号键)
    ).fetchone()
    if not 廊:
        raise 映射破损(f"令号键 {令号键} 的廊令 {索引['令号']} 不存在")
    return 廊, 集合


def 核对一键(c, 令号键: str) -> dict:
    索引 = 索引行(c, 令号键)
    if not 索引:
        return {
            "令号键": 令号键,
            "口径": 口径,
            "索引令号": "",
            "廊令号集合": [],
            "廊行增量": 0,
            "补投增量": 0,
            "valid": False,
            "说明": "无索引",
        }
    集合 = 廊令号集合(c, 令号键)
    # 增量按「该键名下实际行数 - 首见前水位」算；首见前水位恒为 0，故即行数。
    廊行增量 = len(集合) - 索引["基线廊行"]
    补投增量 = len(键补投条(c, 令号键)) - 索引["基线补投"]
    # 廊行复用口径：单键只许一条廊行（重复打第二枪不得再开行）。
    唯一 = len(集合) == 1 and 集合[0] == 索引["令号"]
    在廊 = bool(
        c.execute(
            "SELECT 1 FROM 指令廊 WHERE 令号=? AND 令号键=?", (索引["令号"], 令号键)
        ).fetchone()
    )
    # 复用零增量：首见那一枪计 1 廊行（离线再计 1 补投条），此后重打不再涨。
    valid = 唯一 and 在廊 and 廊行增量 == 1 and 补投增量 in (0, 1)
    说明 = "键到廊令可核 · 单键单廊行" if valid else "索引与廊行/水位不一致"
    return {
        "令号键": 令号键,
        "口径": 口径,
        "索引令号": 索引["令号"],
        "索引设备键": 索引["设备键"],
        "令号集合重合": 唯一,
        "廊令号集合": 集合,
        "廊行增量": 廊行增量,
        "补投增量": 补投增量,
        "valid": valid,
        "说明": 说明,
    }


def 核对全部(c) -> list[dict]:
    键们 = [
        r["令号键"]
        for r in c.execute(
            "SELECT 令号键 FROM 令号键索引 ORDER BY 建立时, 令号键"
        ).fetchall()
    ]
    return [核对一键(c, k) for k in 键们]


def 摘要(
    复用: bool,
    令号: str,
    状态: str,
    令号键: str,
    廊行增量: int,
    补投增量: int,
    说明: str,
    **额外,
) -> dict:
    出 = {
        "令号": 令号,
        "状态": 状态,
        "令号键": 令号键,
        "复用": 复用,
        "廊行增量": 廊行增量,
        "补投增量": 补投增量,
        "口径": 口径,
        "说明": 说明,
    }
    出.update(额外)
    return 出
