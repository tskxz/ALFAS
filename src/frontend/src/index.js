import React from "react";
import ReactDOM from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router-dom";

import Home from "./pages/home.jsx";
import HealthAreas from "./pages/health-areas.jsx";
import News from "./pages/news.jsx";
import Agenda from "./pages/agenda.jsx";
import NotFound from "./pages/404.jsx";
import Registar from "./pages/register.jsx";
import Login from "./pages/login.jsx";
import Profile from "./pages/profile.jsx";
import { ResourceCatalog, ResourceLearning } from "./pages/resources.jsx";

import ProtectedRoute from "./components/protectedroute.jsx";


import "./styles/css/pages/public.css";
import "./styles/css/components/navbar.css";
import "./styles/css/components/footer.css";

const router = createBrowserRouter([
  {
    path: "/",
    element: <Home />,
    errorElement: <NotFound />,
  },
  {
    path: "/areas-de-saude",
    element: <HealthAreas />,
    errorElement: <NotFound />,
  },
  {
    path: "/noticias",
    element: <News />,
    errorElement: <NotFound />,
  },
  {
    path: "/agenda",
    element: <Agenda />,
    errorElement: <NotFound />,
  },
  {
    path: "/registar",
    element: <Registar />,
    errorElement: <NotFound />,
  },
  {
    path: "/login",
    element: <Login />,
    errorElement: <NotFound />,
  },
  {
    path: "/recursos",
    element: <ResourceCatalog />,
    errorElement: <NotFound />,
  },
  {
    path: "/recursos/:resourceId",
    element: (
      <ProtectedRoute>
        <ResourceLearning />
      </ProtectedRoute>
    ),
    errorElement: <NotFound />,
  },
  {
    path: "/perfil",
    element: (
      <ProtectedRoute>
        <Profile />
      </ProtectedRoute>
    ),
    errorElement: <NotFound />,
  },
]);

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
);

