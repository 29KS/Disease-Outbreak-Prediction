import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { DiseaseService } from '../services/disease.service';
import { HttpClient } from '@angular/common/http';
import { marked } from 'marked';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';

@Component({
  selector: 'app-screening',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './screening.component.html',
  styleUrl: './screening.component.css'
})

export class ScreeningComponent {
  symptoms = [
    'abdominal_pain',
    'abnormal_menstruation',
    'acidity',
    'altered_sensorium',
    'anxiety',
    'back_pain',
    'belly_pain',
    'blurred_and_distorted_vision',
    'breathlessness',
    'chest_pain',
    'chills',
    'cold_hands_and_feets',
    'cough',
    'dehydration',
    'diarrhoea',
    'dizziness',
    'fatigue',
    'headache',
    'high_fever',
    'itching',
    'joint_pain',
    'lethargy',
    'loss_of_appetite',
    'mild_fever',
    'muscle_pain',
    'nausea',
    'runny_nose',
    'shivering',
    'skin_rash',
    'stomach_pain',
    'sweating',
    'throat_irritation',
    'vomiting',
    'muscle_weakness',
    'weakness_in_limbs',
    'weakness_of_one_body_side',
    'weight_loss',
    'yellowing_of_eyes',
    'yellowish_skin'
  ];
  selectedSymptoms: string[] = [];
  predictedDisease = '';
  confidence: number | null = null;
  errorMessage = '';
  loading = false;
  searchTerm = '';

    demoLocation = 'Jaipur, Rajasthan';
    locationStatus = 'Sample location · Preview only';

    demoTemperature = 30;
    demoCondition = 'Partly cloudy';
    demoHumidity = 55;
    demoRainfall = 2;

    locationChecking = false;
    // Gemini recommendations modal
    showRecommendationsModal = false;
    recommendationsLoading = false;
    recommendationsText = '';
    recommendationsError = '';
    recommendationsHtml: SafeHtml = '';

  constructor(private diseaseService: DiseaseService,private http: HttpClient, private sanitizer: DomSanitizer) {}

  toggleSymptom(symptom: string, checked: boolean): void {
    if (checked && !this.selectedSymptoms.includes(symptom)) {
      this.selectedSymptoms.push(symptom);
    } else if (!checked) {
      this.selectedSymptoms = this.selectedSymptoms.filter(
        item => item !== symptom
      );
    }
  }

  predictDisease(): void {
    this.errorMessage = '';
    this.predictedDisease = '';
    this.confidence = null;

    if (this.selectedSymptoms.length === 0) {
      this.errorMessage = 'Please select at least one symptom.';
      return;
    }

    this.loading = true;

    this.diseaseService.predictDisease(this.selectedSymptoms).subscribe({
      next: (response) => {
        this.predictedDisease = response.predicted_disease;
        this.confidence = response.confidence;
        this.loading = false;
      },
      error: (error) => {
        this.errorMessage =
          typeof error.error?.detail === 'string'
            ? error.error.detail
            : 'Prediction failed. Please check the backend and try again.';

        this.loading = false;
      }
    });
  }
  // Search ke basis par symptoms filter honge.
get filteredSymptoms(): string[] {
  const query = this.searchTerm.trim().toLowerCase();

  if (!query) {
    return this.symptoms;
  }

  return this.symptoms.filter(symptom =>
    symptom.replaceAll('_', ' ').toLowerCase().includes(query)
  );
}

// Sabhi selected symptoms clear karna.
clearSymptoms(): void {
  this.selectedSymptoms = [];
  this.errorMessage = '';
  this.resetPrediction();
}

// Purani prediction ko reset karna.
resetPrediction(): void {
  this.predictedDisease = '';
  this.confidence = null;
  this.errorMessage = '';

  this.showRecommendationsModal = false;
  this.recommendationsLoading = false;
  this.recommendationsText = '';
  this.recommendationsError = '';
  this.recommendationsHtml = '';
}

// Abhi sirf UI preview hai.
// Koi real GPS ya weather API call nahi hoti.
previewLocationDetection(): void {
  this.locationChecking = true;

  this.demoLocation = 'Location detection preview';
  this.locationStatus = 'GPS and weather integration not enabled';

  this.locationChecking = false;
}

// Confidence value ko progress bar ke valid range mein rakhna.
get confidenceBarWidth(): number {
  if (this.confidence === null || !Number.isFinite(this.confidence)) {
    return 0;
  }

  return Math.max(0, Math.min(100, this.confidence));
}

detectLocation(): void {
  if (!navigator.geolocation) {
    this.locationStatus = 'Geolocation is not supported.';
    return;
  }

  this.locationChecking = true;
  this.locationStatus = 'Requesting location permission...';

  navigator.geolocation.getCurrentPosition(
    (position) => {
      const latitude = position.coords.latitude;
      const longitude = position.coords.longitude;

      // Initially show coordinates
      this.demoLocation =
        `Lat: ${latitude.toFixed(4)}, Lon: ${longitude.toFixed(4)}`;

      this.locationStatus = 'Fetching location name...';

      // Convert coordinates into a readable location
      this.http.get<any>(
        'https://nominatim.openstreetmap.org/reverse',
        {
          params: {
            lat: latitude.toString(),
            lon: longitude.toString(),
            format: 'jsonv2',
            addressdetails: '1',
            'accept-language': 'en'
          }
        }
      ).subscribe({
        next: (response) => {
          const address = response.address ?? {};
        
          // Prefer actual city-level fields
          const city =
            address.state_district ||
            address.town ||
            address.village ||
            address.city_district ||
            address.locality ||
            '';
        
          const area =
            address.suburb ||
            address.neighbourhood ||
            address.quarter ||
            address.residential ||
            '';
        
          const state = address.state || '';
          const country = address.country || '';
        
          const locationName = [
            city,
            area,
            state,
            country
          ]
            .filter(Boolean)
            .filter((value, index, array) =>
              array.indexOf(value) === index
            )
            .join(', ');
        
          this.demoLocation =
            locationName || 'City name unavailable';
        
          this.locationStatus = locationName
            ? 'Location detected successfully.'
            : 'City name unavailable.';
        
          this.locationChecking = false;
        
          // Check the exact address fields returned by the API
          console.log('Address returned by API:', address);
        },
        error: (error) => {
          console.error('Reverse geocoding error:', error);

          this.locationStatus =
            'Coordinates detected, but location name could not be fetched.';

          this.locationChecking = false;
        }
      });

      console.log('Latitude:', latitude);
      console.log('Longitude:', longitude);
    },

    (error) => {
      this.locationChecking = false;

      switch (error.code) {
        case error.PERMISSION_DENIED:
          this.locationStatus = 'Location permission denied.';
          break;
        case error.POSITION_UNAVAILABLE:
          this.locationStatus = 'Location unavailable.';
          break;
        case error.TIMEOUT:
          this.locationStatus = 'Location request timed out.';
          break;
        default:
          this.locationStatus = 'Unable to detect location.';
      }
    },

    {
      enableHighAccuracy: true,
      timeout: 10000,
      maximumAge: 60000
    }
  );
}

getRecommendations(): void {
  if (!this.predictedDisease) {
    return;
  }

  this.showRecommendationsModal = true;
  this.recommendationsLoading = true;
  this.recommendationsText = '';
  this.recommendationsError = '';

  this.diseaseService.getRecommendations(
    this.predictedDisease,
    this.selectedSymptoms
  ).subscribe({
    next: async (response) => {
      this.recommendationsText = response.recommendations;
    
      const html = await marked.parse(response.recommendations);
    
      this.recommendationsHtml =
        this.sanitizer.bypassSecurityTrustHtml(html);
    
      this.recommendationsLoading = false;
    },
    error: (error) => {
      this.recommendationsError =
        typeof error.error?.detail === 'string'
          ? error.error.detail
          : 'Unable to load recommendations. Please try again.';

      this.recommendationsLoading = false;
    }
  });
}

closeRecommendationsModal(): void {
  this.showRecommendationsModal = false;
}
}