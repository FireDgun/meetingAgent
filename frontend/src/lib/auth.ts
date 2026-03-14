import api from "./api";

export async function login(
  email: string,
  password: string
): Promise<string> {
  const res = await api.post("/api/auth/login", { email, password });
  const token = res.data.access_token;
  localStorage.setItem("token", token);
  return token;
}

export async function register(
  email: string,
  name: string,
  password: string
): Promise<string> {
  const res = await api.post("/api/auth/register", { email, name, password });
  const token = res.data.access_token;
  localStorage.setItem("token", token);
  return token;
}

export function logout() {
  localStorage.removeItem("token");
  window.location.href = "/login";
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("token");
}

export function isAuthenticated(): boolean {
  return !!getToken();
}
