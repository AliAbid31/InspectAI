import { Injectable, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { TelemetryData } from '../models/telemetry.model';

@Injectable({
  providedIn: 'root'
})
export class InspectionService {
  private readonly BASE_URL = 'http://localhost:8000/api/v1';

  telemetry = signal<TelemetryData | null>(null);
  isLoading = signal<boolean>(false);
  selectedLine = signal<string>('line_1');

  setLine(lineId: string) {
    this.selectedLine.set(lineId);
    this.fetchTelemetry().subscribe();
  }

  constructor(private http: HttpClient) {}

  fetchTelemetry(): Observable<TelemetryData> {
    this.isLoading.set(true);
    return this.http.get<TelemetryData>(`${this.BASE_URL}/telemetry`).pipe(
      tap((data) => {
        this.telemetry.set(data);
        this.isLoading.set(false);
      })
    );
  }

  inspectPart(file: File): Observable<any> {
    const formData = new FormData();
    formData.append('file', file);

    return this.http.post(`${this.BASE_URL}/inspect`, formData).pipe(
      tap(() => {
        this.fetchTelemetry().subscribe();
      })
    );
  }
}