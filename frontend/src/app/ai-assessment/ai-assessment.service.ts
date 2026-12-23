// import { Injectable } from '@angular/core';
// import { HttpClient, HttpHeaders } from '@angular/common/http';
// import { Observable } from 'rxjs';

// export interface AssessmentResponse {
//   normalized_symptoms: string[];
//   symptom_extraction: {
//     present_symptoms: string[];
//     absent_symptoms: string[];
//     uncertain_symptoms: string[];
//     duration?: string | null;
//     severity?: string | null;
//     notes: string[];
//   };
//   ai_assessment: {
//     summary: string;
//     most_supported_possibility?: string | null;
//     possible_conditions: Array<{
//       disease: string;
//       evidence_support_score: number;
//       why_it_appears: string;
//       supporting_symptoms: string[];
//       missing_or_uncertain_information: string[];
//       evidence_basis: string[];
//       evidence_limitations: string;
//     }>;
//     weather_assessment: string;
//     outbreak_assessment: string;
//     research_findings: Array<{ pmid?: string; title?: string; finding?: string; limitation?: string }>;
//     precautions: string[];
//     when_to_seek_care: string;
//     limitations: string;
//     score_note: string;
//   };
//   medical_research: {
//     available: boolean;
//     records: Array<{
//       pmid: string; title: string; pubdate?: string; source?: string;
//       abstract?: string; full_text_excerpt?: string | null; pmcid?: string | null; pubmed_url?: string;
//       full_text_url?: string | null; content_type?: string;
//     }>;
//     message?: string;
//   };
//   weather_evidence: {
//     available: boolean;
//     location?: string;
//     country?: string;
//     start_date?: string;
//     end_date?: string;
//     days_requested?: number;
//     daily: Array<{
//       date: string; temperature_mean_c?: number | null;
//       precipitation_sum_mm?: number | null;
//       relative_humidity_mean_percent?: number | null;
//     }>;
//     message?: string;
//     source?: string;
//     summary?: { mean_temperature_c?: number | null; total_precipitation_mm?: number | null; mean_relative_humidity_percent?: number | null };
//   };
//   outbreak_news: {
//     available: boolean;
//     articles: Array<{ title?: string; url?: string; source?: string; published_at?: string; language?: string; description?: string | null; content?: string | null; provider?: string }> ;
//     message?: string;
//   };
//   nearby_healthcare: {
//     available: boolean;
//     facilities: Array<{ name: string; type?: string; address?: string; map_url?: string }>;
//     message?: string;
//     source?: string;
//   };
//   existing_model: {
//     available: boolean;
//     predictions: Array<{ disease: string; model_score_percent: number }>;
//     score_note: string;
//   };
//   agent_status: Record<string, string>;
//   location_context?: string;
//   disclaimer: string;
// }

// @Injectable({ providedIn: 'root' })
// export class AiAssessmentService {
//   private readonly baseUrl = 'http://127.0.0.1:8001/api';

//   constructor(private http: HttpClient) {}

//   private authOptions() {
//     const token = sessionStorage.getItem('access_token');
//     return { headers: new HttpHeaders({ Authorization: `Bearer ${token || ''}` }) };
//   }

//   getSymptoms(): Observable<{ symptoms: string[] }> {
//     return this.http.get<{ symptoms: string[] }>(`${this.baseUrl}/symptoms`, this.authOptions());
//   }

//   assess(payload: {
//     description: string;
//     selected_symptoms: string[];
//     location?: string;
//     language?: string;
//   }): Observable<AssessmentResponse> {
//     return this.http.post<AssessmentResponse>(`${this.baseUrl}/assessment`, payload, this.authOptions());
//   }
// }


import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface AssessmentResponse {
  normalized_symptoms: string[];
  symptom_extraction: {
    present_symptoms: string[];
    absent_symptoms: string[];
    uncertain_symptoms: string[];
    duration?: string | null;
    severity?: string | null;
    notes: string[];
  };
  ai_assessment: {
    summary: string;
    most_supported_possibility?: string | null;
    possible_conditions: Array<{
      disease: string;
      evidence_support_score: number;
      why_it_appears: string;
      supporting_symptoms: string[];
      missing_or_uncertain_information: string[];
      evidence_basis: string[];
      evidence_limitations: string;
    }>;
    weather_assessment: string;
    outbreak_assessment: string;
    research_findings: Array<{ pmid?: string; title?: string; finding?: string; limitation?: string }>;
    precautions: string[];
    when_to_seek_care: string;
    limitations: string;
    score_note: string;
  };
  medical_research: {
    available: boolean;
    records: Array<{
      pmid: string; title: string; pubdate?: string; source?: string;
      pmcid?: string | null; pubmed_url?: string;
      content_type?: string;
    }>;
    message?: string;
  };
  weather_evidence: {
    available: boolean;
    location?: string;
    country?: string;
    start_date?: string;
    end_date?: string;
    days_requested?: number;
    daily: Array<{
      date: string; temperature_mean_c?: number | null;
      precipitation_sum_mm?: number | null;
      relative_humidity_mean_percent?: number | null;
    }>;
    message?: string;
    source?: string;
  };
  outbreak_news: {
    available: boolean;
    articles: Array<{ title?: string; url?: string; source?: string; published_at?: string; language?: string }>;
    message?: string;
  };
  nearby_healthcare: {
    available: boolean;
    facilities: Array<{ name: string; type?: string; address?: string; map_url?: string }>;
    message?: string;
    source?: string;
  };
  existing_model: {
    available: boolean;
    predictions: Array<{ disease: string; model_score_percent: number }>;
    score_note: string;
  };
  agent_status: Record<string, string>;
  location_context?: string;
  disclaimer: string;
}

@Injectable({ providedIn: 'root' })
export class AiAssessmentService {
  private readonly baseUrl = 'http://127.0.0.1:8001/api';

  constructor(private http: HttpClient) {}

  private authOptions() {
    const token = sessionStorage.getItem('access_token');
    return { headers: new HttpHeaders({ Authorization: `Bearer ${token || ''}` }) };
  }

  getSymptoms(): Observable<{ symptoms: string[] }> {
    return this.http.get<{ symptoms: string[] }>(`${this.baseUrl}/symptoms`, this.authOptions());
  }

  assess(payload: {
    description: string;
    selected_symptoms: string[];
    location?: string;
    language?: string;
  }): Observable<AssessmentResponse> {
    return this.http.post<AssessmentResponse>(`${this.baseUrl}/assessment`, payload, this.authOptions());
  }
}
