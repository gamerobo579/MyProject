import { Icon } from "./Icon";

export function Pagination({ page, pages, onPage }: { page: number; pages: number; onPage: (n: number) => void }) {
  if (pages <= 1) return null;
  const set = new Set([1, pages, page - 1, page, page + 1]);
  if (page <= 3) [2, 3, 4].forEach((n) => set.add(n));
  if (page >= pages - 2) [pages - 1, pages - 2, pages - 3].forEach((n) => set.add(n));
  const nums = [...set].filter((n) => n >= 1 && n <= pages).sort((a, b) => a - b);
  return (
    <nav className="pager" aria-label="Страницы">
      <button className="pg" disabled={page <= 1} onClick={() => onPage(page - 1)} aria-label="Назад"><Icon name="arrowL" /></button>
      {nums.map((n, i) => (
        <span key={n} className="row gap-8">
          {i > 0 && n - nums[i - 1] > 1 && <span className="dim">…</span>}
          <button className={`pg${n === page ? " is-on" : ""}`} aria-current={n === page ? "page" : undefined} onClick={() => onPage(n)}>{n}</button>
        </span>
      ))}
      <button className="pg" disabled={page >= pages} onClick={() => onPage(page + 1)} aria-label="Вперёд"><Icon name="arrow" /></button>
    </nav>
  );
}
