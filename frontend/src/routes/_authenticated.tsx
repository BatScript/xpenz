import { createFileRoute, Outlet, redirect } from "@tanstack/react-router"
import { useAuth } from "@/store/auth"

export const Route = createFileRoute("/_authenticated")({
    beforeLoad: ({ location }) => {
        const { user } = useAuth.getState() // access zustand outside React
        const isAuth = Boolean(user.token)

        if (!isAuth) {
            throw redirect({
                to: "/auth/login",
                search: {
                    redirect: location.pathname, // where user tried to go
                },
            })
        }
    },
    component: () => {
        return (
            <>
                <h1>Woohoo Authenticated</h1>
                <Outlet />
            </>
        )
    },
})
