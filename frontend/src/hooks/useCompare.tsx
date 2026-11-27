import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

const KEY = "qonys.cmp";
export const MAX_COMPARE = 4;
const read = (): number[] => {
  try {
    return (JSON.parse(localStorage.getItem(KEY) || "[]") as number[]).slice(0, MAX_COMPARE);
  } catch {
    return [];
  }
};

interface CompareCtx {
  ids: number[];
  full: boolean;
  toggle: (id: number) => void;
  remove: (id: number) => void;
  clear: () => void;
}
const Ctx = createContext<CompareCtx | null>(null);

export function CompareProvider({ children }: { children: ReactNode }) {
  const [ids, setIds] = useState<number[]>(read);
  const save = useCallback((next: number[]) => {
    localStorage.setItem(KEY, JSON.stringify(next));
    setIds(next);
  }, []);
  const value = useMemo<CompareCtx>(() => ({
    ids,
    full: ids.length >= MAX_COMPARE,
    toggle: (id) => save(ids.includes(id) ? ids.filter((i) => i !== id) : ids.length < MAX_COMPARE ? [...ids, id] : ids),
    remove: (id) => save(ids.filter((i) => i !== id)),
    clear: () => save([]),
  }), [ids, save]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useCompare(): CompareCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("CompareProvider missing");
  return c;
}
