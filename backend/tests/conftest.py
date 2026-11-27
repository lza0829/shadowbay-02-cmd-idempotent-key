import importlib
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

根 = Path(__file__).resolve().parent.parent
预置 = 根.parent / "fixtures"


def _清模块():
    for 名 in list(sys.modules):
        if 名 == "app" or 名.startswith("app."):
            del sys.modules[名]


@pytest.fixture()
def 库目录(monkeypatch):
    d = Path(tempfile.mkdtemp(prefix="sb-"))
    monkeypatch.setenv("数据目录", str(d))
    monkeypatch.setenv("预置目录", str(预置))
    _清模块()
    from app import seed

    seed.初始化库()
    yield d
    _清模块()
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture()
def 客户端(库目录):
    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.fixture()
def 核心(库目录):
    模块 = importlib.import_module("app.routers.核心")
    return 模块
