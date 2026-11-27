// Loads the Yandex Maps JavaScript API 2.1 once. The key is the *public* JS-API key (restrict it by domain in the
// Yandex developer console); server secrets never reach the browser.
/* eslint-disable @typescript-eslint/no-explicit-any */
declare global {
  interface Window {
    ymaps: any;
  }
}

export const YANDEX_KEY: string = import.meta.env.VITE_YANDEX_MAPS_API_KEY ?? "";

let loading: Promise<any> | null = null;

export function loadYmaps(): Promise<any> {
  if (window.ymaps?.Map) return Promise.resolve(window.ymaps);
  if (!loading) {
    loading = new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = `https://api-maps.yandex.ru/2.1/?lang=ru_RU${YANDEX_KEY ? `&apikey=${encodeURIComponent(YANDEX_KEY)}` : ""}`;
      s.async = true;
      s.onload = () => window.ymaps.ready(() => resolve(window.ymaps));
      s.onerror = () => {
        loading = null;
        reject(new Error("Не удалось загрузить Яндекс Карты. Проверьте подключение или блокировщик рекламы."));
      };
      document.head.appendChild(s);
    });
  }
  return loading;
}
