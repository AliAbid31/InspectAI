import { Routes } from '@angular/router';

export const routes: Routes = [
  { path: '', redirectTo: 'dashboard', pathMatch: 'full' },
  {
    path: 'dashboard',
    loadComponent: () => import('./pages/dashboard/dashboard.component').then(m => m.DashboardComponent)
  },
  {
    path: 'live-inspection',
    loadComponent: () => import('./pages/live-inspection/live-inspection.component').then(m => m.LiveInspectionComponent)
  },
  {
    path: 'rejects-gallery',
    loadComponent: () => import('./pages/rejects-gallery/rejects-gallery.component').then(m => m.RejectsGalleryComponent)
  },
  { path: '**', redirectTo: 'dashboard' }
];