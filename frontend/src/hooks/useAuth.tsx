import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { ApiError, api, getToken, setToken } from "../services/api";
import type { Card, User } from "../types/api";

const GUEST_KEY = "qonys.fav";
const readGuest = (): number[] => {
  try {
    return JSON.parse(localStorage.getItem(GUEST_KEY) || "[]");
  } catch {
    return [];
  }
};

interface AuthCtx {
  user: User | null;
  ready: boolean;
  favorites: Set<number>;
  toggleFavorite: (id: number) => Promise<void>;
  savedCards: () => Promise<Card[]>;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, name?: string) => Promise<void>;
  logout: () => void;
}

const Ctx = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  const [favorites, setFavorites] = useState<Set<number>>(new Set(readGuest()));

  // restore the session
  useEffect(() => {
    if (!getToken()) return setReady(true);
    api.me().then(
      async (u) => {
        setUser(u);
        const r = await api.favorites();
        setFavorites(new Set(r.ids));
      },
      (e) => e instanceof ApiError && e.status === 401 && setToken(null),
    ).finally(() => setReady(true));
  }, []);

  const afterAuth = useCallback(async (res: { token: string; user: User }) => {
    setToken(res.token);
    setUser(res.user);
    const merged = await api.mergeFavorites(readGuest()); // guest selections move into the account
    localStorage.removeItem(GUEST_KEY);
    setFavorites(new Set(merged.ids));
  }, []);

  const value = useMemo<AuthCtx>(() => ({
    user, ready, favorites,
    toggleFavorite: async (id) => {
      const has = favorites.has(id);
      const next = new Set(favorites);
      has ? next.delete(id) : next.add(id);
      setFavorites(next); // optimistic
      try {
        if (user) await (has ? api.removeFavorite(id) : api.addFavorite(id));
        else localStorage.setItem(GUEST_KEY, JSON.stringify([...next]));
      } catch (e) {
        setFavorites(favorites);
        throw e;
      }
    },
    savedCards: async () => (user ? (await api.favorites()).items : favorites.size ? api.batch([...favorites]) : []),
    login: async (email, password) => afterAuth(await api.login({ email, password })),
    register: async (email, password, name) => afterAuth(await api.register({ email, password, name })),
    logout: () => {
      setToken(null);
      setUser(null);
      setFavorites(new Set(readGuest()));
    },
  }), [user, ready, favorites, afterAuth]);

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth(): AuthCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("AuthProvider missing");
  return c;
}
