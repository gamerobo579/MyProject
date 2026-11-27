import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export default function Auth() {
  const { login, register } = useAuth();
  const nav = useNavigate();
  const next = (useLocation().state as { next?: string } | null)?.next ?? "/favorites";
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await (mode === "login" ? login(email, password) : register(email, password, name));
      nav(next);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-grid">
      <form className="auth-form" onSubmit={submit} noValidate>
        <div className="tabs" role="tablist">
          <button type="button" role="tab" aria-selected={mode === "login"} className={`tab${mode === "login" ? " is-on" : ""}`} onClick={() => setMode("login")}>Вход</button>
          <button type="button" role="tab" aria-selected={mode === "register"} className={`tab${mode === "register" ? " is-on" : ""}`} onClick={() => setMode("register")}>Регистрация</button>
        </div>
        <div><h1 className="h2">{mode === "login" ? "Войдите в Qonys" : "Создайте аккаунт"}</h1>
          <p className="p mt-8">Аккаунт нужен, чтобы избранное сохранялось на сервере и было доступно с любого устройства. Сохранённое как гость перенесётся автоматически.</p></div>
        {mode === "register" && <label className="field"><span className="label">Имя (необязательно)</span><input className="input" autoComplete="name" value={name} onChange={(e) => setName(e.target.value)} /></label>}
        <label className="field"><span className="label">E-mail</span><input className="input" type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" /></label>
        <label className="field"><span className="label">Пароль {mode === "register" && "(не короче 8 символов)"}</span>
          <input className="input" type="password" required minLength={8} autoComplete={mode === "login" ? "current-password" : "new-password"} value={password} onChange={(e) => setPassword(e.target.value)} /></label>
        {error && <div className="form-error" role="alert">{error}</div>}
        <button className="btn btn--primary btn--lg" disabled={busy || !email || password.length < 8}>{busy ? "Подождите…" : mode === "login" ? "Войти" : "Зарегистрироваться"}</button>
        <p className="xs">Мы храним только e-mail, имя и хэш пароля (scrypt). E-mail не подтверждается письмом. Вход через Google и SMS не поддерживается. <Link to="/about#data" className="link-arrow" style={{ fontSize: 12 }}>О данных</Link></p>
      </form>
      <div className="auth-photo" aria-hidden="true">
        <img src="/img/hero.jpg" alt="" />
        <div style={{ position: "absolute", left: 48, bottom: 48, right: 48, color: "#fff" }}>
          <div className="display" style={{ color: "#fff", fontSize: 40 }}>Найдите не просто жильё. Найдите место для жизни.</div>
        </div>
      </div>
    </div>
  );
}
