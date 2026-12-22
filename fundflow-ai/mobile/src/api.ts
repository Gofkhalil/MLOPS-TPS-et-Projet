import { Platform } from 'react-native';

export const API_BASE = Platform.OS === 'web'
  ? ''
  : process.env.EXPO_PUBLIC_API_URL ?? 'http://10.0.2.2:8000';
export type Overview={date:string;categories:number;fund_count:number;net_assets_mad:number;net_flow_mad:number|null;by_category:{category:string;net_assets_mad:number;fund_count:number;market_share_pct:number}[]};
export async function marketOverview():Promise<Overview>{const r=await fetch(`${API_BASE}/api/v1/market/overview`);if(!r.ok)throw new Error(`API ${r.status}`);return r.json()}
export async function marketHistory(category:string,limit=52){const q=new URLSearchParams({category,limit:String(limit)});const r=await fetch(`${API_BASE}/api/v1/market/history?${q}`);if(!r.ok)throw new Error(`API ${r.status}`);return r.json()}

export type MobilePrediction = {
  request_id: string;
  model_version: string;
  predicted_net_flow_mad: number;
  direction: string;
  exceptional_outflow_score_uncalibrated: number | null;
  observation_date: string;
  target_date: string;
  baseline?: { predicted_net_flow_mad: number };
  explanation?: { method: string; available: boolean; reason?: string; contributions?: { name: string; value: number }[] };
};

export class MobileSessionExpired extends Error {}

async function mobilePost<T>(path: string, input: Record<string, string>, token?: string): Promise<T> {
  const lan = Platform.OS === 'web' ? '' : (process.env.EXPO_PUBLIC_LAB_URL ?? API_BASE.replace(/:8000\/?$/, ':8086'));
  const response = await fetch(`${lan}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: JSON.stringify(input),
  });
  if (!(response.headers.get('content-type') || '').includes('application/json')) {
    throw new Error('Le service de prédiction mobile est indisponible.');
  }
  const body = await response.json();
  if (token && response.status === 401) throw new MobileSessionExpired('Session terminée. Génère un nouveau code sur le PC.');
  if (!response.ok) throw new Error(body.error || 'Calcul indisponible.');
  return body;
}

export async function connectMobile(code: string) {
  const result = await mobilePost<{ token: string }>('/mobile-api/connect/', { code });
  return result.token;
}

export function predictOnMobile(token: string, input: Record<string, string>) {
  return mobilePost<MobilePrediction>('/mobile-api/predict/', input, token);
}
