import { useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import LoginPage from "./pages/LoginPage";
import ResearchPage from "./pages/ResearchPage";

export default function App() {
  const [session, setSession] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem("deepscope-session") || "null");
    } catch {
      return null;
    }
  });

  function signIn(next) {
    sessionStorage.setItem("deepscope-session", JSON.stringify(next));
    setSession(next);
  }

  function signOut() {
    sessionStorage.removeItem("deepscope-session");
    setSession(null);
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={
            session ? (
              <ResearchPage session={session} onSignOut={signOut} />
            ) : (
              <LoginPage onSignIn={signIn} />
            )
          }
        />

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
