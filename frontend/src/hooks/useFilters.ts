import { useCallback, useMemo } from "react";
import { useSearchParams } from "react-router-dom";
import { cleanFilters, filtersToParams, parseFilters, type Filters, type Sort } from "../types/filters";

/**
 * Filters + sort + page are kept in the URL query string. Search, map and shared links therefore always show the
 * same result set, and filters survive switching between list and map view.
 */
export function useFilters() {
  const [sp, setSp] = useSearchParams();
  const filters = useMemo(() => parseFilters(sp), [sp]);
  const sort = (sp.get("sort") as Sort) || "newest";
  const page = Math.max(1, Number(sp.get("page")) || 1);
  const key = sp.toString();

  const apply = useCallback(
    (next: Filters, opts: { sort?: Sort; keepPage?: boolean } = {}) => {
      const p = filtersToParams(cleanFilters(next), { sort: (opts.sort ?? sort) === "newest" ? undefined : opts.sort ?? sort });
      if (opts.keepPage && page > 1) p.set("page", String(page));
      setSp(p, { replace: false });
    },
    [setSp, sort, page],
  );
  const setSort = useCallback((s: Sort) => apply(filters, { sort: s }), [apply, filters]);
  const setPage = useCallback(
    (n: number) => {
      const p = new URLSearchParams(sp);
      if (n <= 1) p.delete("page");
      else p.set("page", String(n));
      setSp(p);
      window.scrollTo({ top: 0, behavior: "smooth" });
    },
    [sp, setSp],
  );
  const reset = useCallback(() => setSp(new URLSearchParams()), [setSp]);

  /** Query string for the API: current filters (optionally overridden) + sort + paging. */
  const apiParams = useCallback(
    (over: Partial<Filters> = {}, extra: Record<string, string | number | undefined> = {}) =>
      filtersToParams({ ...filters, ...over }, { sort, ...extra }),
    [filters, sort],
  );
  /** Same filters as a query string for links (e.g. list <-> map). */
  const search = useMemo(() => {
    const p = new URLSearchParams(sp);
    p.delete("page");
    return p.toString() ? `?${p}` : "";
  }, [sp]);

  return { filters, sort, page, key, apply, setSort, setPage, reset, apiParams, search };
}
