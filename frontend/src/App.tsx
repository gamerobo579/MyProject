import { useEffect } from "react";
import { BrowserRouter, Link, Route, Routes, useLocation } from "react-router-dom";
import { AuthProvider } from "./hooks/useAuth";
import { CompareProvider } from "./hooks/useCompare";
import { Layout } from "./layouts/Layout";
import About from "./pages/About";
import Auth from "./pages/Auth";
import Compare from "./pages/Compare";
import Favorites from "./pages/Favorites";
import Home from "./pages/Home";
import MapPage from "./pages/MapPage";
import Property from "./pages/Property";
import Search from "./pages/Search";

function ScrollToTop() {
  const { pathname, hash } = useLocation();
  useEffect(() => { if (!hash) window.scrollTo(0, 0); }, [pathname, hash]);
  return null;
}

function NotFound() {
  return (
    <div className="wrap sec"><div className="state"><h1 className="h2">Страница не найдена</h1><p className="p">Проверьте адрес или вернитесь на главную.</p><Link className="btn btn--primary btn--sm" to="/">На главную</Link></div></div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <CompareProvider>
          <ScrollToTop />
          <Routes>
            <Route element={<Layout />}>
              <Route index element={<Home />} />
              <Route path="search" element={<Search />} />
              <Route path="property/:id" element={<Property />} />
              <Route path="favorites" element={<Favorites />} />
              <Route path="compare" element={<Compare />} />
              <Route path="about" element={<About />} />
              <Route path="auth" element={<Auth />} />
              <Route path="*" element={<NotFound />} />
            </Route>
            <Route element={<Layout bare />}>
              <Route path="map" element={<MapPage />} />
            </Route>
          </Routes>
        </CompareProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
