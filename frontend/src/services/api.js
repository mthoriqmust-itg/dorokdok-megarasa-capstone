import axios from 'axios';

// Membuat instance axios menggunakan Environment Variable dari file .env
const api = axios.create({
    // Vite akan otomatis membaca variabel yang diawali VITE_
    baseURL: `${import.meta.env.VITE_API_URL}/api/v1`, 
});

// Interceptor: Otomatis menyisipkan Token JWT ke setiap request (kalau user sudah login)
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export default api;