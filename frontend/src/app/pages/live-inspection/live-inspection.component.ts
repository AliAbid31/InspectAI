import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { InspectionService } from '../../services/inspection.service';

@Component({
  selector: 'app-live-inspection',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './live-inspection.component.html'
})
export class LiveInspectionComponent {
  // Gestion d'état du Zoom
  zoomLevel = signal<number>(1.0);
  
  // Gestion d'état des Calques (Layers)
  showRaw = signal<boolean>(true);
  showOpencv = signal<boolean>(false);
  showMetrics = signal<boolean>(true);
  showHeatmap = signal<boolean>(true);

  // Simulation d'éjection mécanique
  isEjecting = signal<boolean>(false);
  reportExported = signal<boolean>(false);

  constructor(public inspectionService: InspectionService) {}

  zoomIn() {
    this.zoomLevel.update(z => Math.min(z + 0.25, 3.5));
  }

  zoomOut() {
    this.zoomLevel.update(z => Math.max(z - 0.25, 0.5));
  }

  zoomReset() {
    this.zoomLevel.set(1.0);
  }

  toggleLayer(layer: 'raw' | 'opencv' | 'metrics' | 'heat') {
    switch(layer) {
      case 'raw': this.showRaw.update(v => !v); break;
      case 'opencv': this.showOpencv.update(v => !v); break;
      case 'metrics': this.showMetrics.update(v => !v); break;
      case 'heat': this.showHeatmap.update(v => !v); break;
    }
  }

  triggerEject() {
    this.isEjecting.set(true);
    setTimeout(() => this.isEjecting.set(false), 1200);
  }

  exportPdf() {
    this.reportExported.set(true);
    setTimeout(() => this.reportExported.set(false), 2000);
  }
}