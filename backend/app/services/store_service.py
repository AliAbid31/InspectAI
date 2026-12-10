from datetime import datetime

class ProductionStore:
    def __init__(self):
        self.total_inspected = 14520
        self.defects_detected = 232
        self.latencies = [38.0]
        
        self.defect_counts = {
            "Surface Scratches": 104,
            "Drill Hole Deviations": 70,
            "Thermal Deformations": 58
        }
        
        self.rejects_history = []

    def record_inspection(self, verdict: str, defect_type: str, latency: float, img: str):
        self.total_inspected += 1
        self.latencies.append(latency)
        if len(self.latencies) > 100:
            self.latencies.pop(0)  
        if verdict == "FAIL":
            self.defects_detected += 1
            if defect_type in self.defect_counts:
                self.defect_counts[defect_type] += 1
            else:
                self.defect_counts[defect_type] = 1
            self.rejects_history.insert(0, {
                "id": self.total_inspected,
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "defect_type": defect_type,
                "image_b64": img
            })
            if len(self.rejects_history) > 50:
                self.rejects_history.pop()

    def get_telemetry(self) -> dict:
        compliance = round(((self.total_inspected - self.defects_detected) / self.total_inspected) * 100, 1)
        avg_latency = round(sum(self.latencies) / len(self.latencies), 1)

        total_defects = max(self.defects_detected, 1)
        breakdown = [
            {
                "type_name": name,
                "count": count,
                "percentage": round((count / total_defects) * 100, 1)
            }
            for name, count in self.defect_counts.items()
        ]

        return {
            "line_id": "LINE 01 - Usinage",
            "status": "System Connected",
            "fps": 60,
            "kpis": {
                "total_inspected": self.total_inspected,
                "compliance_rate": compliance,
                "defects_detected": self.defects_detected,
                "avg_inference_time_ms": avg_latency,
                "target_compliance": 97.5,
                "delta_vs_yesterday": 1240
            },
            "breakdown": breakdown,
            "hourly_distribution": [
                {"hour": f"{h}h", "scratches": 5 + (h % 3), "holes": 2 + (h % 2), "deformations": 1}
                for h in range(12)
            ]
        }
    

store = ProductionStore() 