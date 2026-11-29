
import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { API_CONFIG } from '../config/api.config';

export interface DiseasePredictionRequest {
  symptoms: string[];
}

export interface DiseasePredictionResponse {
  predicted_disease: string;
  confidence: number | null;
}

@Injectable({
  providedIn: 'root'
})
export class DiseaseService {

  private readonly apiUrl = `${API_CONFIG.BASE_URL}/disease/predict`;

  constructor(private http: HttpClient) {}

  predictDisease(
    symptoms: string[]
  ): Observable<DiseasePredictionResponse> {

    const requestBody: DiseasePredictionRequest = {
      symptoms: symptoms
    };

    const token = sessionStorage.getItem('access_token');

    const headers = new HttpHeaders({
      Authorization: `Bearer ${token}`
    });

    return this.http.post<DiseasePredictionResponse>(
      this.apiUrl,
      requestBody,
      { headers }
    );
  }
  
getRecommendations(disease: string, symptoms: string[]): Observable<{
  disease: string;
  recommendations: string;
}> {
  const token = sessionStorage.getItem('access_token');

  const headers = new HttpHeaders({
    Authorization: `Bearer ${token}`
  });

  return this.http.post<{
    disease: string;
    recommendations: string;
  }>(
    `${API_CONFIG.BASE_URL}/recommendations/`,
    { disease, symptoms },
    { headers }
  );
}

}
