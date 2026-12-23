
import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: 'login',
    loadComponent: () =>
      import('./auth/login/login.component').then(
        m => m.LoginComponent
      )
  },
  {
    path: 'register',
    loadComponent: () =>
      import('./auth/register/register.component').then(
        m => m.RegisterComponent
      )
  },
  {
    path: 'admin-login',
    loadComponent: () =>
      import('./auth/admin-login/admin-login.component')
        .then(m => m.AdminLoginComponent)
  },
  {
    path: 'admin-dashboard',
    loadComponent: () =>
      import('./admin/admin-dashboard/admin-dashboard.component')
        .then(m => m.AdminDashboardComponent)
  },
  {
    path: '',
    loadComponent: () =>
      import('./home/home.component').then(
        m => m.Home
      )
  },
  {
    path: 'ai-assessment',
    loadComponent: () =>
      import('./ai-assessment/ai-assessment.component').then(
        m => m.AiAssessmentComponent
      )
  },
  {
    path: 'screening',
    loadComponent: () =>
      import('./screening/screening.component').then(
        m => m.ScreeningComponent
      )
  },

  {
    path: '**',
    redirectTo: ''
  }
];
