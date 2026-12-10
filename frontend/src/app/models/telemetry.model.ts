export interface KPICards {
  total_inspected: number;
  compliance_rate: number;
  defects_detected: number;
  avg_inference_time_ms: number;
  target_compliance: number;
  delta_vs_yesterday: number;
}

export interface DefectBreakdown {
  type_name: string;
  count: number;
  percentage: number;
}

export interface TelemetryData {
  line_id: string;
  status: string;
  fps: number;
  kpis: KPICards;
  breakdown: DefectBreakdown[];
  hourly_distribution: Array<{ [key: string]: any }>;
}