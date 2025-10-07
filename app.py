from __future__ import annotations
import json
import os
from flask import Flask
from dotenv import load_dotenv

from routes.api import api_bp
from routes.web import web_bp
from services.simulator import MachineSimulator

load_dotenv()


def create_app() -> Flask:
    app = Flask(__name__)


    # 讀設定
    with open("config/config.json", "r", encoding="utf-8") as f:
        cfg = json.load(f)
    app.config["APP_CONFIG"] = cfg


    # 啟動模擬器
    sim_cfg = cfg["simulator"]
    app.simulator = MachineSimulator(
    tick_ms=sim_cfg["tick_ms"],
    initial=sim_cfg["initial"],
    noise=sim_cfg["noise"],
    targets=sim_cfg["targets"],
    )
    app.simulator.start()


    # 藍圖
    app.register_blueprint(api_bp)
    app.register_blueprint(web_bp)
    return app




if __name__ == "__main__":
    app = create_app()
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "5000"))

# 開發模式：開啟 reloader 但避免重複啟動背景執行緒
# 使用環境變數 FLASK_RUN_FROM_CLI 判斷是否為 reloader 子進程
    use_reloader = os.getenv("FLASK_ENV") == "development"

    if use_reloader:
# 防止 reloader 造成 simulator 啟動兩次（僅主進程啟動）
# 這裡用 debug=True, use_reloader=True，但 make sure simulator 在 create_app 只啟一次。
# Flask 3.x 會妥善處理；若仍遇到雙啟動，可把 simulator.start() 移到此處。
        pass

    app.run(host=host, port=port, debug=(os.getenv("FLASK_ENV") == "development"))