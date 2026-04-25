import { getToken } from "./auth";

export const API_URL = "http://127.0.0.1:8000";

export async function apiRequest(
  path: string,
  options: RequestInit = {}
) {
  const token = getToken();

  const res = await fetch(`${API_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
    ...options,
  });

  const text = await res.text();

  if (!res.ok) {
    throw new Error(text || "API error");
  }

  return text ? JSON.parse(text) : {};
}