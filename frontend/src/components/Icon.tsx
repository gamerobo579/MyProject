// Icon set (24px grid, 1.7 stroke) — ported from designs/src/sprite.js
const PATHS: Record<string, string> = {
    home:'<path d="M4 10.6 12 4l8 6.6V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1z"/>',
    pin:'<path d="M12 21s7-5.6 7-11a7 7 0 1 0-14 0c0 5.4 7 11 7 11Z"/><circle cx="12" cy="10" r="2.6"/>',
    heart:'<path d="M12 20s-7.5-4.6-7.5-9.6A4.4 4.4 0 0 1 12 7.4a4.4 4.4 0 0 1 7.5 3c0 5-7.5 9.6-7.5 9.6Z"/>',
    scale:'<path d="M12 4v16M7 20h10"/><path d="M5 8h14"/><path d="M5 8 2.6 13h4.8L5 8ZM19 8l-2.4 5h4.8L19 8Z"/>',
    search:'<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4 4"/>',
    filter:'<path d="M4 6h16M7 12h10M10 18h4"/>',
    grid:'<rect x="4" y="4" width="7" height="7" rx="1.6"/><rect x="13" y="4" width="7" height="7" rx="1.6"/><rect x="4" y="13" width="7" height="7" rx="1.6"/><rect x="13" y="13" width="7" height="7" rx="1.6"/>',
    list:'<path d="M4 7h16M4 12h16M4 17h16"/>',
    chev:'<path d="m6 9 6 6 6-6"/>',
    arrow:'<path d="M4 12h15M13 6l6 6-6 6"/>',
    arrowL:'<path d="M20 12H5M11 6l-6 6 6 6"/>',
    school:'<path d="M12 4 2.5 8.5 12 13l9.5-4.5L12 4Z"/><path d="M6 10.4V16c0 1.6 2.7 3 6 3s6-1.4 6-3v-5.6"/>',
    kinder:'<rect x="3.5" y="12" width="8" height="8" rx="1.5"/><rect x="12.5" y="12" width="8" height="8" rx="1.5"/><path d="M7.5 12V8.5A2.5 2.5 0 0 1 12 8.5V12"/>',
    cart:'<path d="M3 5h2.2l2.3 9.5h9.2L19 8H6"/><circle cx="9" cy="19" r="1.5"/><circle cx="17" cy="19" r="1.5"/>',
    pharmacy:'<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8.5v7M8.5 12h7"/>',
    hospital:'<path d="M4 20V8.5L12 4l8 4.5V20z"/><path d="M12 10v5M9.5 12.5h5"/>',
    bus:'<rect x="4" y="4" width="16" height="12" rx="2.5"/><path d="M4 11h16"/><circle cx="8" cy="18.5" r="1.4"/><circle cx="16" cy="18.5" r="1.4"/>',
    tree:'<path d="M12 3.5 7 11h3l-2 4.5h8L14 11h3L12 3.5Z"/><path d="M12 15.5V21"/>',
    walk:'<circle cx="13" cy="4.6" r="1.8"/><path d="M11 9.2 8.4 12l2.2 2 .6 5.5M13.6 9.4l2 3.2 2.6 1.2"/>',
    clock:'<circle cx="12" cy="12" r="8"/><path d="M12 8v4.3l2.6 1.6"/>',
    star:'<path d="m12 4 2.4 5 5.6.8-4 3.9 1 5.5L12 16.6 7 19.2l1-5.5-4-3.9 5.6-.8L12 4Z"/>',
    user:'<circle cx="12" cy="8.2" r="3.4"/><path d="M5 20c.6-3.6 3.5-5.6 7-5.6s6.4 2 7 5.6"/>',
    phone:'<path d="M6 3.5h3l1.6 4-2 1.4a11 11 0 0 0 5.5 5.5l1.4-2 4 1.6v3a2 2 0 0 1-2.2 2A16 16 0 0 1 4 5.7 2 2 0 0 1 6 3.5Z"/>',
    mail:'<rect x="3.5" y="5.5" width="17" height="13" rx="2.4"/><path d="m4.5 7.5 7.5 5.5 7.5-5.5"/>',
    lock:'<rect x="5" y="10.5" width="14" height="10" rx="2.4"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>',
    check:'<path d="m5 12.5 4.5 4.5L19 7"/>',
    x:'<path d="M6 6l12 12M18 6 6 18"/>',
    sliders:'<path d="M4 8h9M17 8h3M4 16h4M12 16h8"/><circle cx="15" cy="8" r="2"/><circle cx="10" cy="16" r="2"/>',
    expand:'<path d="M9 4H4v5M15 4h5v5M15 20h5v-5M9 20H4v-5"/>',
    layers:'<path d="m12 3.5 8 4.3-8 4.3-8-4.3 8-4.3Z"/><path d="m4 12.5 8 4.3 8-4.3"/>',
    plus:'<path d="M12 5v14M5 12h14"/>',
    minus:'<path d="M5 12h14"/>',
    target:'<circle cx="12" cy="12" r="7.5"/><circle cx="12" cy="12" r="2.4"/>',
    info:'<circle cx="12" cy="12" r="8"/><path d="M12 11v5M12 8.2v.2"/>',
    area:'<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M8 4v3M16 4v3M4 8h3"/>',
    building:'<path d="M5 20V5.5A1.5 1.5 0 0 1 6.5 4h7A1.5 1.5 0 0 1 15 5.5V20"/><path d="M15 10h3.5A1.5 1.5 0 0 1 20 11.5V20M3 20h18"/><path d="M8 8h4M8 12h4M8 16h4"/>',
    cal:'<rect x="4" y="6" width="16" height="14" rx="2.4"/><path d="M4 10.5h16M9 4v4M15 4v4"/>',
    share:'<path d="M12 15V4M8.5 7.5 12 4l3.5 3.5"/><path d="M5 13v5.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V13"/>',
    shield:'<path d="M12 3.5 5 6v6c0 4 3 7.2 7 8.5 4-1.3 7-4.5 7-8.5V6l-7-2.5Z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    dog:'<circle cx="12" cy="12" r="8"/><path d="M8.5 13.5c1 2 2 3 3.5 3s2.5-1 3.5-3"/><circle cx="9.5" cy="10" r=".8"/><circle cx="14.5" cy="10" r=".8"/>',
    sofa:'<path d="M5 12V9.5A2.5 2.5 0 0 1 7.5 7h9A2.5 2.5 0 0 1 19 9.5V12"/><path d="M3.5 12.5h17V18H3.5z"/><path d="M6 18v2M18 18v2"/>',
    key:'<circle cx="8" cy="8" r="3.5"/><path d="m10.5 10.5 8 8M15.5 15.5l2-2M17.5 17.5l2-2"/>',
    doc:'<path d="M6 3.5h8l4 4V20H6z"/><path d="M14 3.5V8h4"/><path d="M9 12h6M9 15.5h4"/>',
    globe:'<circle cx="12" cy="12" r="8"/><path d="M4.5 9.5h15M4.5 14.5h15M12 4c2 2.4 2 13.6 0 16M12 4c-2 2.4-2 13.6 0 16"/>',
    trend:'<path d="m4 16 5-5 3.5 3.5L20 8"/><path d="M15 8h5v5"/>',
    car:'<path d="M4 16.5v2.2M20 16.5v2.2"/><path d="M3.5 16.5h17v-3.2a2 2 0 0 0-.3-1L17.5 7H6.5l-2.7 5.3a2 2 0 0 0-.3 1v3.2Z"/><path d="M6.6 12.5h10.8"/><circle cx="7.2" cy="14.2" r=".9"/><circle cx="16.8" cy="14.2" r=".9"/>',
    leaf:'<path d="M20 4c-7 0-13 3.4-13 9.5 0 3 2 5.5 5.2 5.5C18.6 19 20 10 20 4Z"/><path d="M5 20c1.6-4 5-7.4 9-9.6"/>',
    wind:'<path d="M3 8h9a2.5 2.5 0 1 0-2.5-2.5"/><path d="M3 12.5h13a2.5 2.5 0 1 1-2.5 2.5"/><path d="M3 17h6"/>',
    factory:'<path d="M3 20V10l5 3V10l5 3V9l5 3v8z"/><path d="M7 20v-3M11 20v-3M15 20v-3"/>',
    ext:'<path d="M14 4h6v6"/><path d="M20 4 11 13"/><path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    alert:'<path d="M12 4.5 21 19.5H3L12 4.5Z"/><path d="M12 10v4M12 16.8v.2"/>',
    eye:'<path d="M2.5 12S6 6.5 12 6.5 21.5 12 21.5 12 18 17.5 12 17.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="2.6"/>',
    eyeoff:'<path d="M4 4l16 16"/><path d="M9.5 9.7A2.7 2.7 0 0 0 12 14.7c.8 0 1.5-.3 2-.9"/><path d="M6.4 7.1C4 8.6 2.5 12 2.5 12S6 17.5 12 17.5c1.6 0 3-.5 4.2-1.3M17.6 15.9c2.2-1.6 3.9-3.9 3.9-3.9S18 6.5 12 6.5c-.7 0-1.4.1-2 .3"/>'
  };

export type IconName = string;

/** Rendered once in the layout; <Icon/> references the symbols with <use>. */
export function IconSprite() {
  return (
    <svg xmlns="http://www.w3.org/2000/svg" style={{ display: "none" }} aria-hidden="true">
      {Object.entries(PATHS).map(([k, v]) => (
        <symbol key={k} id={`i-${k}`} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7"
          strokeLinecap="round" strokeLinejoin="round" dangerouslySetInnerHTML={{ __html: v }} />
      ))}
    </svg>
  );
}

export function Icon({ name, className }: { name: IconName; className?: string }) {
  return (
    <svg className={className} aria-hidden="true">
      <use href={`#i-${name}`} />
    </svg>
  );
}
