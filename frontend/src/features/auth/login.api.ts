import { api } from "@/lib/api";


export const login = async (credentialResponse: any) => {
    return await api.post(
        "http://localhost:8000/auth/google", // your backend URL
        {
            credential: credentialResponse.credential
        },
        {
            withCredentials: true, // important to send/receive cookies
        }
    );
}