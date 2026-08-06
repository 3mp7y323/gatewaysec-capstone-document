"""
ai_engine.py — AI Detection Engine (out-of-band) cho GatewaySec
Logic: XGBoost chính (auto-block) + Isolation Forest lưới zero-day (alert-only).

Khởi động: nạp 4 artifact trong ./models/ vào RAM 1 lần.
Phục vụ:   POST /predict nhận feature (CICFlowMeter) -> verdict + action.

Chạy:  uvicorn ai_engine:app --host 0.0.0.0 --port 8000
"""
import json, os
import numpy as np
import joblib
import xgboost as xgb
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional

# ---- tham số quyết định (chỉnh ở đây) ----
BLOCK_TH   = 0.9    # XGBoost >= ngưỡng này -> auto-block
SUSPECT_TH = 0.5    # XGBoost >= ngưỡng này -> nghi ngờ (alert)
MODELS_DIR = "./models"
OLLAMA_URL = "http://192.168.140.88:11434/api/generate"   # LLM Qwen (Thông) - optional
USE_LLM    = False  # bật True khi muốn LLM giải thích alert

# ===== Nạp artifact 1 lần lúc khởi động =====
print("[+] Nạp model artifact...")
FEATURES = json.load(open(os.path.join(MODELS_DIR, "feature_list.json")))
SCALER   = joblib.load(os.path.join(MODELS_DIR, "scaler.pkl"))
IFOREST  = joblib.load(os.path.join(MODELS_DIR, "iforest_model.pkl"))
XGBM = xgb.XGBClassifier()
XGBM.load_model(os.path.join(MODELS_DIR, "xgboost_model.json"))
try: XGBM.set_params(device="cpu")    # inference CPU, không cần GPU
except Exception: pass
print(f"[+] Sẵn sàng. {len(FEATURES)} feature.")

app = FastAPI(title="GatewaySec AI Engine", version="1.0")

# ===== Schema request =====
class FlowRecord(BaseModel):
    features: Dict[str, float]          # {tên_feature: giá_trị}, theo CICFlowMeter
    src_ip: Optional[str] = None        # để Active Response biết chặn IP nào

class PredictRequest(BaseModel):
    records: List[FlowRecord]

# ===== Hàm dựng vector đúng thứ tự feature_list =====
def build_matrix(records: List[FlowRecord]) -> np.ndarray:
    rows = []
    for r in records:
        try:
            rows.append([float(r.features[f]) for f in FEATURES])
        except KeyError as e:
            raise HTTPException(400, f"Thiếu feature: {e}. Cần đủ {len(FEATURES)} feature.")
    return np.array(rows, dtype=np.float32)

# ===== Logic quyết định 3 tầng =====
def decide(xgb_proba: float, if_anomaly: bool):
    if xgb_proba >= BLOCK_TH:
        return "ATTACK", "BLOCK", round(xgb_proba, 4)
    if xgb_proba >= SUSPECT_TH:
        return "SUSPICIOUS", "ALERT", round(xgb_proba, 4)
    if if_anomaly:                      # XGB nghĩ benign nhưng IF thấy bất thường
        return "ANOMALY_ZERODAY", "ALERT", round(xgb_proba, 4)
    return "BENIGN", "NONE", round(xgb_proba, 4)

# ===== LLM giải thích (optional, nối Ollama Qwen) =====
def explain(verdict, score, src_ip):
    if not USE_LLM:
        return None
    try:
        import requests
        prompt = (f"Cảnh báo bảo mật: verdict={verdict}, threat_score={score}, "
                  f"src_ip={src_ip}. Giải thích ngắn gọn cho SOC analyst và "
                  f"map MITRE ATT&CK technique phù hợp (1-2 câu).")
        r = requests.post(OLLAMA_URL, json={"model":"qwen2.5:3b","prompt":prompt,"stream":False}, timeout=10)
        return r.json().get("response","").strip()
    except Exception as e:
        return f"(LLM offline: {e})"

# ===== Active Response (stub - nối Wazuh sau) =====
def trigger_block(src_ip):
    # TODO: gọi Wazuh Active Response API để ban src_ip
    # Bước sau sẽ nối; giờ chỉ log ý định
    print(f"[BLOCK] yêu cầu chặn IP {src_ip}")

# ===== Endpoints =====
@app.get("/health")
def health():
    return {"status":"ok","features":len(FEATURES),"block_th":BLOCK_TH}

@app.post("/predict")
def predict(req: PredictRequest):
    X = build_matrix(req.records)
    Xs = SCALER.transform(X)                       # CHỈ transform
    xgb_proba = XGBM.predict_proba(Xs)[:, 1]       # P(attack)
    if_anom   = IFOREST.predict(Xs) == -1          # True = bất thường

    results = []
    for i, rec in enumerate(req.records):
        verdict, action, score = decide(float(xgb_proba[i]), bool(if_anom[i]))
        if action == "BLOCK" and rec.src_ip:
            trigger_block(rec.src_ip)
        results.append({
            "src_ip": rec.src_ip,
            "verdict": verdict,
            "action": action,
            "threat_score": score,
            "xgb_proba": round(float(xgb_proba[i]), 4),
            "if_anomaly": bool(if_anom[i]),
            "explanation": explain(verdict, score, rec.src_ip) if action != "NONE" else None,
        })
    summary = {"total": len(results),
               "block": sum(1 for r in results if r["action"]=="BLOCK"),
               "alert": sum(1 for r in results if r["action"]=="ALERT")}
    return {"summary": summary, "results": results}
