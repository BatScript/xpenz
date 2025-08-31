import { GoogleLogin } from "@react-oauth/google"
import { login } from "./login.api"
import { useAuth } from "@/store/auth"
import { useNavigate, useSearch } from "@tanstack/react-router"

const Login = () => {
    const updateUser = useAuth((state) => state.updateUser)
    const navigate = useNavigate()
    const search = useSearch({ from: "/auth/login" }) // adjust route id

    const handleLogin = async (credentialResponse: any) => {
        try {
            const res = await login(credentialResponse)
            if (res.data) {
                updateUser(res.data)
                navigate({
                    to: search?.redirect ?? "/about",
                })
            }
        } catch (err: any) {
            console.error("Login failed:", err.response?.data || err.message)
        }
    }

    return (
        <div className="flex flex-col gap-2 max-w-md mx-auto">
            <GoogleLogin
                onSuccess={handleLogin}
                onError={() => console.log("Login Failed")}
            />
        </div>
    )
}

export default Login
