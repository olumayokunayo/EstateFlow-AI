import {
    createContext,
    useContext,
    useEffect,
    useState,
    type ReactNode,
  } from "react";
  import { authApi, type StaffUser } from "../lib/auth";
  
  interface AuthContextType {
    user: StaffUser | null;
    loading: boolean;
    refreshUser: () => Promise<void>;
    logout: () => Promise<void>;
  }
  
  const AuthContext = createContext<AuthContextType | undefined>(undefined);
  
  export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<StaffUser | null>(null);
    const [loading, setLoading] = useState(true);
  
    async function refreshUser() {
      try {
        const staff = await authApi.me();
        setUser(staff);
      } catch {
        setUser(null);
      } finally {
        setLoading(false);
      }
    }
  
    async function logout() {
      try {
        await authApi.logout();
      } finally {
        setUser(null);
      }
    }
  
    useEffect(() => {
      void refreshUser();
    }, []);
  
    return (
      <AuthContext.Provider
        value={{ user, loading, refreshUser, logout }}
      >
        {children}
      </AuthContext.Provider>
    );
  }
  
  export function useAuth() {
    const context = useContext(AuthContext);
  
    if (!context) {
      throw new Error("useAuth must be used within an AuthProvider");
    }
  
    return context;
  }