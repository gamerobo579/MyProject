import { useState } from "react";
import { Link } from "react-router-dom";
import { ActiveTags } from "../components/ActiveTags";
import { FilterPanel } from "../components/FilterPanel";
import { Icon } from "../components/Icon";
import { ListingCard } from "../components/ListingCard";
import { Pagination } from "../components/Pagination";
import { CardsSkeleton, EmptyState, ErrorState } from "../components/States";
import { useApi } from "../hooks/useApi";
import { useFilters } from "../hooks/useFilters";
import { api } from "../services/api";
import type { Sort } from "../types/filters";
import { fmtNum, plural } from "../utils/format";
import { SORT_LABEL } from "../utils/labels";

const PER_PAGE = 24;

export default function Search() {
  const f = useFilters();
  const [drawer, setDrawer] = useState(false);
  const list = useApi((s) => api.listings(f.apiParams({}, { page: f.page, per_page: PER_PAGE }), s), `list:${f.key}`);
  const facets = useApi((s) => api.facets(s), "facets");
  const meta = useApi((s) => api.meta(s), "meta");
  const sources = meta.data?.sources ?? [];
  const labels = Object.fromEntries(sources.map((s) => [s.key, s.label]));
  const total = list.data?.total;
  const title = f.filters.city ? `в городе ${f.filters.city}` : "в Казахстане";
  const inSet = sources.filter((s) => s.active_listings > 0);
  // a rental search over sources that hold no rentals is explained rather than left as a bare "nothing found"
  const noRentData = !!facets.data && (f.filters.tx ?? []).some((t) => t.startsWith("rent")) && !Object.keys(facets.data.tx).some((t) => t.startsWith("rent"));

  return (
    <>
      <div className="wrap page-head">
        <div className="breadcrumb"><Link to="/">Главная</Link><Icon name="chev" /><b>Поиск</b></div>
        <div className="between wrapflex gap-16 mt-12">
          <div>
            <h1 className="h1">{total == null ? "Объявления" : `${fmtNum(total)} ${plural(total, ["объявление", "объявления", "объявлений"])}`} <span style={{ color: "var(--muted)", fontWeight: 600 }}>{title}</span></h1>
            <p className="p mt-8">Телефон продавца — прямо в карточке, если источник публикует его открыто · собрано из: {inSet.map((s) => s.label).join(", ") || "—"}</p>
          </div>
          <div className="viewtog" role="group" aria-label="Вид">
            <span className="is-on"><Icon name="grid" />Список</span>
            <Link to={`/map${f.search}`}><Icon name="pin" />Карта</Link>
          </div>
        </div>
        <div className="mt-16"><ActiveTags filters={f.filters} sourceLabels={labels} onChange={(n) => f.apply(n)} onReset={f.reset} /></div>
      </div>

      <div className="wrap layout-search">
        <div className={`drawer-backdrop${drawer ? " is-open" : ""}`} onClick={() => setDrawer(false)} />
        <FilterPanel value={f.filters} facets={facets.data} sources={sources} onApply={(n) => f.apply(n)} onReset={f.reset}
          className={drawer ? "is-open" : ""} onClose={() => setDrawer(false)} />

        <section aria-live="polite">
          <div className="toolbar">
            <button className="btn btn--ghost btn--sm filter-fab" onClick={() => setDrawer(true)}><Icon name="sliders" />Фильтры</button>
            <span className="label">Сортировка</span>
            <select className="select select--sm" style={{ width: "auto", minWidth: 170 }} aria-label="Сортировка" value={f.sort} onChange={(e) => f.setSort(e.target.value as Sort)}>
              {Object.entries(SORT_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <span className="xs" style={{ marginLeft: "auto" }}>«Экология» и «Трафик» сортируют от лучшего района; без оценки — в конце</span>
          </div>

          <div className="mt-16">
            {list.error ? <ErrorState message={list.error} onRetry={list.reload} />
              : list.loading && !list.data ? <CardsSkeleton />
              : list.data && list.data.items.length === 0 ? (
                <EmptyState title={noRentData ? "Аренды пока нет" : "Ничего не найдено"} text={noRentData
                  ? `Подключённые сейчас источники (${inSet.map((s) => s.label).join(", ") || "—"}) публикуют только продажу. Аренда появится, когда будет подключён авторизованный фид krisha.kz или olx.kz — см. «Как это работает».`
                  : "Попробуйте ослабить условия: расширить диапазон цены или убрать часть фильтров. Объявления без нужного поля (например, материал дома) в выборку не попадают."}>
                  <button className="btn btn--primary btn--sm" onClick={f.reset}>Сбросить фильтры</button>
                </EmptyState>
              ) : (
                <div style={{ opacity: list.loading ? 0.55 : 1, transition: "opacity .15s" }}>
                  <div className="cards cards--3">{list.data?.items.map((it) => <ListingCard key={it.id} item={it} />)}</div>
                </div>
              )}
          </div>

          {list.data && list.data.pages > 1 && (
            <div className="between wrapflex gap-16 mt-32">
              <span className="sm">Показано {(list.data.page - 1) * PER_PAGE + 1}–{Math.min(list.data.page * PER_PAGE, list.data.total)} из {fmtNum(list.data.total)}</span>
              <Pagination page={list.data.page} pages={list.data.pages} onPage={f.setPage} />
            </div>
          )}
        </section>
      </div>
    </>
  );
}
