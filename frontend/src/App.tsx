import { NavLink, Outlet } from "react-router-dom";

const links = [
  { to: "/", label: "Equipos", end: true },
  { to: "/ligas", label: "Ligas", end: false },
  { to: "/equipos-por-liga", label: "Equipos por liga", end: false },
];

export default function App() {
  return (
    <div className="app">
      <header className="topbar">
        <h1 className="brand">⚽ Organizador de Eventos Futbolísticos</h1>
        <nav className="nav">
          {links.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.end}
              className={({ isActive }) => (isActive ? "nav-link active" : "nav-link")}
            >
              {l.label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}
