const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function post(path, body) {
  const res = await fetch(`${API_URL}/api/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  const data = await res.json().catch(() => ({}));

  if (!res.ok) {
    // FastAPI returns validation errors (422) as a list of {msg} objects
    const message =
      typeof data.detail === "string"
        ? data.detail
        : data.detail?.[0]?.msg || "Something went wrong.";
    const error = new Error(message);
    error.status = res.status;
    throw error;
  }

  return data;
}

export const login = (credentials) => post("login", credentials);

export const logout = (token) => post("logout", { token });

export const runStep = (step, token, payload) =>
  post(step, { token, ...payload });
