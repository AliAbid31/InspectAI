import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-rejects-gallery',
  standalone: true,
  imports: [CommonModule, RouterLink],
  templateUrl: './rejects-gallery.component.html'
})
export class RejectsGalleryComponent {
  activeFilter = signal<string>('all');
  selectedCardId = signal<string>('#RJ-4091');

  setFilter(filter: string) {
    this.activeFilter.set(filter);
  }

  selectCard(id: string) {
    this.selectedCardId.set(id);
  }
}