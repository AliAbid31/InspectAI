export interface PartInspectionResult {
  part_id: string;
  timestamp: string;
  verdict: 'PASS' | 'FAIL';
  confidence: number;
  defect_type?: string;
  defect_area_mm2?: number;
  inference_time_ms: number;
  dimensions: {
    width_mm: number;
    height_mm: number;
    inner_diameter_mm?: number;
    outer_diameter_mm?: number;
  };
  mask_base64?: string;
  image_url: string;
}

export interface MetricSummary {
  total_inspected: number;
  compliance_rate: number;
  defects_detected: number;
  average_latency_ms: number;
}