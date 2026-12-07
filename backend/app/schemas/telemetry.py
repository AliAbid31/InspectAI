from pydantic import BaseModel
from typing import List, Dict

class KPIData(BaseModel):
    total_inspected: int
    compliance_rate: float
    total_defects: int
    avg_inference_time_ms: float
    target_compliance: float
    delta_vs_yesterday: int

class DefectBreakdown(BaseModel):
    type_name: str
    count: int
    percentage: float

class TelemetryResponse(BaseModel):
    line_id: str
    status: str
    fps: int
    kpis: KPIData
    breakdown: List[DefectBreakdown]
    hourly_distribution: List[Dict[str, int]]  