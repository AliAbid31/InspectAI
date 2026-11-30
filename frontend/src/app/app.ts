import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { CommonModule } from '@angular/common';
import { InspectionService } from './services/inspection.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, RouterOutlet, RouterLink, RouterLinkActive],
  templateUrl: './app.component.html'
})
export class AppComponent {
  constructor(public inspectionService: InspectionService) {}

  onLineChange(event: Event) {
    const select = event.target as HTMLSelectElement;
    this.inspectionService.setLine(select.value);
  }
}