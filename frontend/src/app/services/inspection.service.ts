import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { PartInspectionResult, MetricSummary } from '../models/inspection.model';

@Injectable({
  providedIn: 'root'
})
export class InspectionService {
  private readonly API_URL = 'http://localhost:8000/api/v1';

  // État partagé de l'application via Signals
  metrics = signal<MetricSummary>({
    total_inspected: 14520,
    compliance_rate: 98.4,
    defects_detected: 232,
    average_latency_ms: 38
  });

  currentInspection = signal<PartInspectionResult | null>(null);
  selectedLine = signal<string>('line-01');
  isSystemConnected = signal<boolean>(true);
  fps = signal<number>(60);

  constructor(private http: HttpClient) {}

  // Appel au backend FastAPI pour inspecter une nouvelle image
  inspectPart(imageFile: File): Observable<PartInspectionResult> {
    const formData = new FormData();
    formData.append('file', imageFile);

    return this.http.post<PartInspectionResult>(`${this.API_URL}/inspect`, formData).pipe(
      tap((result) => {
        this.currentInspection.set(result);
        // Mise à jour automatique des KPIs
        this.metrics.update(m => ({
          ...m,
          total_inspected: m.total_inspected + 1,
          defects_detected: result.verdict === 'FAIL' ? m.defects_detected + 1 : m.defects_detected
        }));
      })
    );
  }

  setLine(lineId: string) {
    this.selectedLine.set(lineId);
  }
}