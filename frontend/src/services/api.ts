import type { Card, Detail, Facets, Meta, MarkerPage, Page, Surroundings, User } from "../types/api";

const TOKEN_KEY = "qonys.token";
export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t: string | null) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

async function request<T>(path: string, init: RequestInit = {}, signal?: AbortSignal): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (init.body) headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  let res: Response;
  try {
    res = await fetch(`/api${path}`, { ...init, headers, signal });
  } catch (e) {
    if ((e as Error).name === "AbortError") throw e;
    throw new ApiError(0, "Нет связи с сервером. Проверьте подключение и повторите.");
  }
  if (!res.ok) {
    let msg = `Ошибка ${res.status}`;
    try {
      const body = await res.json();
      const d = body.detail;
      msg = typeof d === "string" ? d : Array.isArray(d) ? d.map((x: { msg?: string }) => x.msg).join("; ") : msg;
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(res.status, msg);
  }
  return res.status === 204 ? (undefined as T) : ((await res.json()) as T);
}

const q = (sp: URLSearchParams) => (sp.toString() ? `?${sp}` : "");

export const api = {
  listings: (sp: URLSearchParams, s?: AbortSignal) => request<Page>(`/listings${q(sp)}`, {}, s),
  markers: (sp: URLSearchParams, s?: AbortSignal) => request<MarkerPage>(`/listings/map${q(sp)}`, {}, s),
  listing: (id: number | string, s?: AbortSignal) => request<Detail>(`/listings/${id}`, {}, s),
  similar: (id: number | string, s?: AbortSignal) => request<Card[]>(`/listings/${id}/similar`, {}, s),
  surroundings: (id: number | string, s?: AbortSignal) => request<Surroundings>(`/listings/${id}/surroundings`, {}, s),
  batch: (ids: number[], s?: AbortSignal) => request<Card[]>(`/listings/batch?ids=${ids.join(",")}`, {}, s),
  compare: (ids: number[], s?: AbortSignal) => request<Detail[]>(`/listings/compare?ids=${ids.join(",")}`, {}, s),
  meta: (s?: AbortSignal) => request<Meta>("/meta", {}, s),
  facets: (s?: AbortSignal) => request<Facets>("/facets", {}, s),
  register: (b: { email: string; password: string; name?: string }) =>
    request<{ token: string; user: User }>("/auth/register", { method: "POST", body: JSON.stringify(b) }),
  login: (b: { email: string; password: string }) =>
    request<{ token: string; user: User }>("/auth/login", { method: "POST", body: JSON.stringify(b) }),
  me: () => request<User>("/auth/me"),
  favorites: () => request<{ ids: number[]; items: Card[] }>("/favorites"),
  addFavorite: (id: number) => request<void>(`/favorites/${id}`, { method: "PUT" }),
  removeFavorite: (id: number) => request<void>(`/favorites/${id}`, { method: "DELETE" }),
  mergeFavorites: (ids: number[]) =>
    request<{ ids: number[]; items: Card[] }>("/favorites/merge", { method: "POST", body: JSON.stringify({ ids }) }),
};
