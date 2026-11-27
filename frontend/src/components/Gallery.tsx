import { useEffect, useState } from "react";
import { createPortal } from "react-dom";
import { Icon } from "./Icon";

type Img = { s?: string; m?: string; l?: string };

export function Gallery({ images, alt }: { images: Img[]; alt: string }) {
  const [open, setOpen] = useState<number | null>(null);
  const list = images.filter((i) => i.l || i.m || i.s);
  useEffect(() => {
    if (open === null) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(null);
      if (e.key === "ArrowRight") setOpen((i) => (i === null ? i : (i + 1) % list.length));
      if (e.key === "ArrowLeft") setOpen((i) => (i === null ? i : (i - 1 + list.length) % list.length));
    };
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = ""; };
  }, [open, list.length]);

  if (!list.length) return <div className="gallery gallery--1"><div className="g"><div className="ph-empty photo" style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", color: "var(--muted)" }}>Источник не предоставил фотографий</div></div></div>;
  const tiles = list.slice(0, 3);
  return (
    <>
      <div className={`gallery${list.length === 1 ? " gallery--1" : ""}`}>
        {tiles.map((im, i) => (
          <button key={i} className="g" onClick={() => setOpen(i)} aria-label={`Фото ${i + 1} из ${list.length}`}>
            <img referrerPolicy="no-referrer" src={i === 0 ? im.l || im.m : im.m || im.s} alt={i === 0 ? alt : ""} loading={i === 0 ? "eager" : "lazy"} decoding="async" />
            {i === tiles.length - 1 && list.length > 3 && <span className="more"><Icon name="grid" />Все {list.length} фото</span>}
          </button>
        ))}
      </div>
      {open !== null && createPortal(
        <div className="lightbox" role="dialog" aria-modal="true" aria-label="Галерея" onClick={() => setOpen(null)}>
          <img referrerPolicy="no-referrer" src={list[open].l || list[open].m} alt={`${alt}, фото ${open + 1}`} onClick={(e) => e.stopPropagation()} />
          <button className="lb-btn" style={{ top: 18, right: 18 }} aria-label="Закрыть" onClick={() => setOpen(null)}><Icon name="x" /></button>
          {list.length > 1 && <>
            <button className="lb-btn" style={{ left: 18 }} aria-label="Назад" onClick={(e) => { e.stopPropagation(); setOpen((open - 1 + list.length) % list.length); }}><Icon name="arrowL" /></button>
            <button className="lb-btn" style={{ right: 18 }} aria-label="Вперёд" onClick={(e) => { e.stopPropagation(); setOpen((open + 1) % list.length); }}><Icon name="arrow" /></button>
          </>}
          <span className="lb-count">{open + 1} / {list.length}</span>
        </div>, document.body)}
    </>
  );
}
