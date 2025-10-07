from __future__ import annotations
from flask import Blueprint, jsonify, request, current_app
from pydantic import BaseModel, Field, ValidationError


api_bp = Blueprint("api", __name__)


# ── Pydantic Schemas ────────────────────────────────────────────────────────
class ControlPayload(BaseModel):
    temp_out: float | None = Field(None, ge=10, le=35)
    flow_rate: float | None = Field(None, ge=0, le=100)


# ── Plain REST endpoints ────────────────────────────────────────────────────
@api_bp.get("/api/status")
def get_status():
    cfg = current_app.config["APP_CONFIG"]
    sys_info = cfg["system"]
    return jsonify({
    "system": sys_info,
    "targets": current_app.simulator.targets
    })


@api_bp.get("/api/sensors")
def get_sensors():
    return jsonify(current_app.simulator.read_sensors())


@api_bp.post("/api/control")
def post_control():
    try:
        payload = ControlPayload(**request.json)
    except (TypeError, ValidationError) as e:
        return jsonify({"error": str(e)}), 400

    result = current_app.simulator.set_setpoints(
        temp_out=payload.temp_out,
        flow_rate=payload.flow_rate,
        )
    return jsonify({"ok": True, **result})


# ── Redfish-like minimal endpoints ─────────────────────────────────────────
@api_bp.get("/redfish/v1")
def redfish_root():
    return jsonify({
        "v": 1,
        "Systems": "/redfish/v1/Systems",
        "Chassis": "/redfish/v1/Chassis/1",
})


@api_bp.get("/redfish/v1/Systems")
def redfish_systems():
    sysinfo = current_app.config["APP_CONFIG"]["system"]
    return jsonify({
        "Members": [{
        "@id": sysinfo["system_id"],
        "@odata.id": "/redfish/v1/Systems/1",
        "Vendor": sysinfo["vendor"],
        "Location": sysinfo["location"]
    }]
})


@api_bp.get("/redfish/v1/Chassis/1/Sensors")
def redfish_sensors():
    s = current_app.simulator.read_sensors()
    return jsonify({
        "Temperature": {
            "Inlet": s["temp_in"],
            "Outlet": s["temp_out"]
},
        "Pressure": {
            "Inlet": s["pressure_in"],
            "Outlet": s["pressure_out"]
},
"FlowRate": s["flow_rate"]
})