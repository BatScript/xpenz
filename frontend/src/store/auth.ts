import { create } from "zustand"
import { devtools } from "zustand/middleware"

export type User = {
    token?: string
    user: {
        name?: string
        email?: string
    }
}

type AuthState = {
    user: User
    updateUser: (user: User) => void
    clearUser: () => void
}

export const useAuth = create<AuthState>()(
    devtools((set) => ({
        user: { token: undefined, user: { name: undefined, email: undefined } },
        updateUser: (res) =>
            set(() => ({
                user: {
                    token: res.token ?? "",
                    user: {
                        name: res.user?.name ?? "",
                        email: res.user?.email ?? "",
                    },
                },
            })),
        clearUser: () => set({ user: { token: undefined, user: { name: undefined, email: undefined } } }),
    }))
)
