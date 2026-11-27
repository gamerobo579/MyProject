import type { ReactNode } from "react";
import { Icon } from "./Icon";

export function CardsSkeleton({ n = 6 }: { n?: number }) {
  return (
    <div className="cards" aria-busy="true" aria-label="Загрузка">
      {Array.from({ length: n }, (_, i) => (
        <div key={i} className="pcard" style={{ height: 470 }}>
          <div className="skeleton" style={{ height: 224, borderRadius: 0 }} />
          <div style={{ padding: 18, display: "grid", gap: 12 }}>
            <div className="skeleton" style={{ height: 26, width: "55%" }} />
            <div className="skeleton" style={{ height: 18 }} />
            <div className="skeleton" style={{ height: 18, width: "80%" }} />
            <div className="skeleton" style={{ height: 26, width: "70%" }} />
          </div>
        </div>
      ))}
    </div>
  );
}

export function EmptyState({ title, text, children }: { title: string; text?: string; children?: ReactNode }) {
  return (
    <div className="state">
      <Icon name="search" />
      <h3 className="h4">{title}</h3>
      {text && <p className="p" style={{ maxWidth: 460 }}>{text}</p>}
      {children}
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="state" role="alert">
      <Icon name="alert" />
      <h3 className="h4">Не удалось загрузить данные</h3>
      <p className="p" style={{ maxWidth: 460 }}>{message}</p>
      {onRetry && <button className="btn btn--ghost btn--sm" onClick={onRetry}>Повторить</button>}
    </div>
  );
}

export function Spinner({ label }: { label?: string }) {
  return <span className="row gap-8 sm"><span className="spinner" />{label}</span>;
}
