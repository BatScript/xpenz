// lib/axios.ts
import axios, { AxiosError } from "axios"
import type { AxiosInstance, AxiosRequestConfig } from 'axios'
import { useAuth } from "@/store/auth"

let isRefreshing = false
let failedQueue: { resolve: (value?: unknown) => void; reject: (error: unknown) => void }[] = []

const processQueue = (error: unknown, token: string | null = null) => {
    failedQueue.forEach((prom) => {
        if (error) {
            prom.reject(error)
        } else {
            prom.resolve(token)
        }
    })
    failedQueue = []
}

export const api: AxiosInstance = axios.create({
    baseURL: import.meta.env.VITE_API_URL, // adjust
    withCredentials: true, // so refresh cookie is sent
})

// Attach access token
api.interceptors.request.use((config: AxiosRequestConfig) => {
    const { user } = useAuth.getState()
    if (user?.token) {
        config.headers = {
            ...config.headers,
            Authorization: `Bearer ${user.token}`,
        }
    }
    return config
})

// Handle 401 → refresh logic
api.interceptors.response.use(
    (response) => response,
    async (error: AxiosError) => {
        const originalRequest: any = error.config

        if (error.response?.status === 401 && !originalRequest._retry) {
            if (isRefreshing) {
                return new Promise((resolve, reject) => {
                    failedQueue.push({ resolve, reject })
                })
                    .then((token) => {
                        originalRequest.headers["Authorization"] = `Bearer ${token}`
                        return api(originalRequest)
                    })
                    .catch((err) => Promise.reject(err))
            }

            originalRequest._retry = true
            isRefreshing = true

            try {
                const res = await axios.post(
                    `${import.meta.env.VITE_API_URL}/auth/refresh`,
                    {},
                    { withCredentials: true }
                )

                const newToken = (res.data as { token: string }).token
                useAuth.getState().updateUser({ token: newToken, user: useAuth.getState().user.user })

                processQueue(null, newToken)
                originalRequest.headers["Authorization"] = `Bearer ${newToken}`
                return api(originalRequest)
            } catch (err) {
                processQueue(err, null)
                useAuth.getState().clearUser()
                return Promise.reject(err)
            } finally {
                isRefreshing = false
            }
        }

        return Promise.reject(error)
    }
)
