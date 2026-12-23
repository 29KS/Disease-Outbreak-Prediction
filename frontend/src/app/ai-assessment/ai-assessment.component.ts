import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AiAssessmentService, AssessmentResponse } from './ai-assessment.service';

@Component({
  selector: 'app-ai-assessment',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './ai-assessment.component.html',
  styleUrl: './ai-assessment.component.css'
})
export class AiAssessmentComponent implements OnInit {
  description = '';
  location = '';
  language = '';
  symptoms: string[] = [];
  filteredSymptoms: string[] = [];
  selectedSymptoms: string[] = [];
  search = '';
  loading = false;
  error = '';
  result: AssessmentResponse | null = null;

  constructor(private service: AiAssessmentService) {}

  ngOnInit(): void {
    this.service.getSymptoms().subscribe({
      next: response => {
        this.symptoms = response.symptoms || [];
        this.filteredSymptoms = this.symptoms;
      },
      error: () => this.error = 'Could not load the legacy model symptom list. You can still describe symptoms in natural language.'
    });
  }

  filterSymptoms(): void {
    const q = this.search.trim().toLowerCase();
    this.filteredSymptoms = this.symptoms.filter(s =>
      s.replaceAll('_', ' ').toLowerCase().includes(q)
    );
  }

  toggle(symptom: string, checked: boolean): void {
    if (checked && !this.selectedSymptoms.includes(symptom)) {
      this.selectedSymptoms = [...this.selectedSymptoms, symptom];
    } else if (!checked) {
      this.selectedSymptoms = this.selectedSymptoms.filter(s => s !== symptom);
    }
  }

  analyze(): void {
    this.error = '';
    this.result = null;
    if (!this.description.trim() && this.selectedSymptoms.length === 0) {
      this.error = 'Describe your symptoms or select at least one symptom.';
      return;
    }
    this.loading = true;
    this.service.assess({
      description: this.description,
      selected_symptoms: this.selectedSymptoms,
      location: this.location.trim() || undefined,
      language: this.language.trim() || undefined
    }).subscribe({
      next: response => { this.result = response; this.loading = false; },
      error: err => {
        this.error = err.error?.detail || 'Assessment failed. Check the backend and API configuration.';
        this.loading = false;
      }
    });
  }

  clear(): void {
    this.description = '';
    this.location = '';
    this.language = '';
    this.selectedSymptoms = [];
    this.result = null;
    this.error = '';
  }

  trackBySymptom(_: number, item: string): string { return item; }
}
