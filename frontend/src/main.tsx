import React from "react";
import ReactDOM from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router-dom";

import App from "./App";
import EquiposPage from "./pages/EquiposPage";
import LigasPage from "./pages/LigasPage";
import LigaDetailPage from "./pages/LigaDetailPage";
import EquiposPorLigaPage from "./pages/EquiposPorLigaPage";
import "./index.css";

const router = createBrowserRouter([
  {
    path: "/",
    element: <App />,
    children: [
      { index: true, element: <EquiposPage /> },
      { path: "ligas", element: <LigasPage /> },
      { path: "ligas/:id", element: <LigaDetailPage /> },
      { path: "equipos-por-liga", element: <EquiposPorLigaPage /> },
    ],
  },
]);

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
);
