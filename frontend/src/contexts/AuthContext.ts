import { createContext } from "react";
import type { User } from "../api/auth";

export type AuthContextType = {
  user: User | null;
  loading: boolean;
  login: (
    email: string,
    password: string
  ) => Promise<void>;
  logout: () => void;
};

export const AuthContext =
  createContext<AuthContextType | undefined>(
    undefined
  );