import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-admin-login',
  standalone: true,
  imports: [FormsModule, CommonModule, RouterLink],
  templateUrl: './admin-login.component.html',
  styleUrl: './admin-login.component.css'
})
export class AdminLoginComponent {
  email = '';
  password = '';
  errorMessage = '';
  loading = false;

  constructor(
    private authService: AuthService,
    private router: Router
  ) {}

  onLogin() {
    this.errorMessage = '';

    if (!this.email.trim() || !this.password) {
      this.errorMessage = 'Please enter your admin email and password.';
      return;
    }

    this.loading = true;

    this.authService.adminLogin({
      email: this.email.trim(),
      password: this.password
    }).subscribe({
      next: (response) => {
        this.loading = false;

        // Temporary response check
        if (response.user?.role !== 'ADMIN') {
          this.errorMessage = 'Admin access denied.';
          return;
        }

        // Navigate after successful admin login.
        // Dashboard route will be configured separately.
        this.router.navigate(['/admin-dashboard']);
      },
      error: (error) => {
        this.loading = false;

        this.errorMessage =
          error.error?.detail ||
          error.error?.message ||
          'Admin login failed. Check your credentials.';
      }
    });
  }
}
