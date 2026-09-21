import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { authApi, clearTokens, getRole } from "@/lib/auth-client";
import type { DonorProfile, RequesterProfile } from "@/types";

type Role = "donor" | "requester";

type User = DonorProfile | RequesterProfile;

interface AuthContextValue {
  role: Role | null;
  user: User | null;
  loading: boolean;
  login: (role: Role) => void;
  logout: () => void;
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [role, setRole] = useState<Role | null>(null);
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const abortRef = useRef<AbortController | null>(null);

  const refresh = useCallback(async (signal?: AbortSignal) => {
    const currentRole = getRole();
    if (!currentRole) {
      setUser(null);
      setRole(null);
      setLoading(false);
      return;
    }

    try {
      // Try to refresh the token first
      if (currentRole === "donor") {
        await authApi.refreshDonor();
        const profile = await authApi.getDonorMe();
        setUser(profile);
      } else {
        await authApi.refreshRequester();
        const profile = await authApi.getRequesterMe();
        setUser(profile);
      }
      setRole(currentRole);
    } catch {
      if (!signal?.aborted) {
        setUser(null);
        setRole(null);
        clearTokens();
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const login = useCallback((newRole: Role) => {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setLoading(true);
    void (async () => {
      try {
        if (newRole === "donor") {
          setUser(await authApi.getDonorMe());
        } else {
          setUser(await authApi.getRequesterMe());
        }
        setRole(newRole);
      } catch {
        if (!controller.signal.aborted) {
          setUser(null);
          setRole(null);
          clearTokens();
        }
      } finally {
        if (abortRef.current === controller) {
          abortRef.current = null;
        }
        setLoading(false);
      }
    })();
  }, []);

  const logout = useCallback(() => {
    abortRef.current?.abort();
    abortRef.current = null;
    // Clear cookies via API
    const role = getRole();
    if (role === "donor") {
      authApi.logoutDonor().catch(() => {});
    } else if (role === "requester") {
      authApi.logoutRequester().catch(() => {});
    }
    clearTokens();
    setRole(null);
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ role, user, loading, login, logout, refresh }),
    [role, user, loading, login, logout, refresh]
  );

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
