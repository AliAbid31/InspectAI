import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { InspectionService } from '../../services/inspection.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent implements OnInit {

  constructor(public inspectionService: InspectionService) {}

  ngOnInit(): void {
    this.inspectionService.fetchTelemetry().subscribe();

    setInterval(() => {
      this.inspectionService.fetchTelemetry().subscribe();
    }, 5000);
  }
}