export type DataStatus = "current" | "delayed" | "stale" | "unavailable" | "estimated";

export type AqiCategory =
  | "good"
  | "moderate"
  | "sensitive"
  | "poor"
  | "very_poor"
  | "severe"
  | "unknown";

export type SupportedLanguage = "en" | "hi" | "te";

export type NavSection =
  | "overview"
  | "air-quality"
  | "location-map"
  | "daily-planner"
  | "indoor-air"
  | "sustainable-living"
  | "environmental-impact"
  | "assistant"
  | "settings";

export interface LocationRef {
  id: string;
  name: string;
  country: string;
  region?: string | null;
  latitude: number;
  longitude: number;
  timezone_name: string;
  population?: number | null;
}

export interface StationReading {
  station_id: string;
  name: string;
  latitude: number;
  longitude: number;
  us_aqi: number | null;
  pm25: number | null;
  category: AqiCategory;
  source_type: string;
  distance_km?: number | null;
}

export interface PollutantReading {
  code: string;
  label: string;
  value: number | null;
  unit: string;
  who_24h_guideline: number | null;
  exceeds_who_guideline: boolean | null;
  source: string;
  observation_timestamp: string | null;
  status: DataStatus;
}

export interface AirQualityResponse {
  location: LocationRef;
  aqi: number | null;
  aqi_standard: string;
  aqi_category: AqiCategory;
  category_label: string;
  health_advisory_summary: string;
  dominant_pollutant: string | null;
  pollutants: PollutantReading[];
  source: string;
  source_reference: string;
  observation_timestamp: string | null;
  retrieval_timestamp: string;
  status: DataStatus;
  is_synthetic_aqi: boolean;
  data_notice: string | null;
  nearby_stations: StationReading[];
}

export interface WeatherResponse {
  location: LocationRef;
  temperature_c: number | null;
  apparent_temperature_c: number | null;
  humidity_percent: number | null;
  wind_speed_kmh: number | null;
  wind_direction_deg: number | null;
  surface_pressure_hpa: number | null;
  precipitation_mm: number | null;
  weather_condition: string;
  stagnation_risk: string;
  stagnation_explanation: string;
  source: string;
  source_reference: string;
  observation_timestamp: string | null;
  retrieval_timestamp: string;
  status: DataStatus;
}

export interface HourlyTrendPoint {
  timestamp: string;
  hour_label: string;
  us_aqi: number | null;
  pm25: number | null;
  pm10: number | null;
  no2: number | null;
  o3: number | null;
  temperature_c: number | null;
  wind_speed_kmh: number | null;
  is_forecast: boolean;
}

export interface TrendsResponse {
  location: LocationRef;
  hours_requested: number;
  points: HourlyTrendPoint[];
  lowest_exposure_window: string | null;
  peak_pollution_window: string | null;
  source: string;
  retrieval_timestamp: string;
  status: DataStatus;
}

export interface CityComparisonItem {
  location: LocationRef;
  aqi: number | null;
  aqi_standard: string;
  aqi_category: AqiCategory;
  category_label: string;
  pm25: number | null;
  pm10: number | null;
  temperature_c: number | null;
  wind_speed_kmh: number | null;
  status: DataStatus;
  observation_timestamp: string | null;
}

export interface ExplainableRecommendation {
  rule_id: string;
  category: string;
  title: string;
  recommendation: string;
  evidence: string;
  reason: string;
  confidence: string;
  limitation: string;
  alternative: string;
  priority: string;
}

export interface DecisionEngineOutput {
  location: LocationRef;
  situation_category: AqiCategory;
  stagnation_risk: string;
  data_status: DataStatus;
  official_advisory_action: string;
  lowest_exposure_window: string | null;
  recommendations: ExplainableRecommendation[];
  trace_steps: Array<{ step: number; name: string; summary: string }>;
  safety_constraints: string[];
}

export interface RoutineSlot {
  time_window: string;
  phase: string;
  action_title: string;
  guidance: string;
  exposure_level: string;
  low_emission_alternative: string;
  evidence_note: string;
}

export interface DailyPlannerResponse {
  plan_id: string;
  plan_date: string;
  location: LocationRef;
  persona: string;
  aqi_snapshot: number | null;
  aqi_category: AqiCategory;
  data_status: DataStatus;
  summary: string;
  slots: RoutineSlot[];
  decision_output: DecisionEngineOutput;
  ai_narrative: string | null;
  used_fallback: boolean;
  disclaimer: string;
}

export interface IndoorGuidanceItem {
  topic: string;
  title: string;
  recommendation: string;
  timing_advice: string;
  reason: string;
  low_cost_hack: string;
  priority: string;
}

export interface IndoorGuidanceResponse {
  location: LocationRef;
  outdoor_aqi: number | null;
  outdoor_pm25: number | null;
  outdoor_category: AqiCategory;
  data_status: DataStatus;
  ventilation_verdict: string;
  recommended_ventilation_window: string | null;
  sensor_limitation_notice: string;
  guidance_items: IndoorGuidanceItem[];
  ai_summary: string | null;
  used_fallback: boolean;
}

export interface EmissionFactorInfo {
  mode: string;
  label: string;
  kg_co2e_per_pkm: number;
  source: string;
  assumptions: Record<string, string>;
}

export interface TransportOptionResult {
  mode: string;
  label: string;
  distance_km: number;
  emission_factor_kg_per_km: number;
  estimated_emissions_kg_per_trip: number;
  weekly_emissions_kg: number;
  annual_emissions_kg: number;
  factor_source: string;
  boundary_note: string;
}

export interface ImpactCalculateResponse {
  formula: string;
  current_option: TransportOptionResult;
  alternative_option: TransportOptionResult;
  savings_per_trip_kg: number;
  weekly_savings_kg: number;
  annual_savings_kg: number;
  percent_reduction: number;
  assumptions: string[];
  aqi_scope_disclaimer: string;
  sustainable_tips: string[];
  ai_explanation: string | null;
  saved_estimate_id: string | null;
}

export interface SustainableAlternativeCard {
  id: string;
  domain: string;
  title: string;
  description: string;
  cost_level: string;
  estimated_benefit_note: string;
  best_when: string;
  assumptions: string;
}

export interface KnowledgeSourceCitation {
  id: string;
  title: string;
  source: string;
  published_or_updated: string;
  jurisdiction: string;
  applicable_standard: string;
  reference_url: string;
}

export interface StructuredAssistantReply {
  reply_mode?: "conversational" | "advisory" | string;
  direct_answer: string;
  environmental_context: string;
  personalized_recommendations: string[];
  explanation: string;
  sustainable_alternative: string;
  data_limitations: string;
  safety_disclaimer: string;
}

export interface AssistantChatResponse {
  session_id: string;
  message_id: string;
  language: SupportedLanguage;
  structured_reply: StructuredAssistantReply;
  formatted_text: string;
  sources: KnowledgeSourceCitation[];
  decision_output: DecisionEngineOutput;
  model_used: string;
  used_fallback: boolean;
  safety_checks_passed: boolean;
  created_at: string;
}

export interface AuthSessionResponse {
  user_id: string;
  display_name: string;
  email: string | null;
  is_anonymous: boolean;
  preferred_language: SupportedLanguage;
  access_token: string;
  token_type: string;
}

export interface UserPreferencesPayload {
  preferred_language: SupportedLanguage;
  preferred_location: LocationRef;
  persona: string;
  commute_mode: string;
  commute_duration_minutes: number;
  work_schedule: {
    start_hour: number;
    end_hour: number;
    days: string;
  };
  activity_preferences: {
    outdoor_frequency: string;
    preferred_window: string;
    intensity: string;
    household_size: number;
  };
  indoor_resources: {
    has_air_purifier: boolean;
    has_kitchen_exhaust: boolean;
    housing_type: string;
    can_control_windows: boolean;
    cooking_smoke_level: string;
    uses_incense_or_candles: boolean;
  };
  accessibility_preferences: {
    simple_language: boolean;
    high_contrast_charts: boolean;
  };
}
