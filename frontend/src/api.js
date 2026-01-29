import axios from 'axios';

const api = axios.create({
    baseURL: '',
});

export const analyzeImage = async (file) => {
    const formData = new FormData();
    formData.append('image', file);
    const response = await api.post('/api/analyze/image', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

export const fetchHistory = async () => {
    const response = await api.get('/api/history');
    return response.data;
};

export const analyzeVideo = async (file) => {
    const formData = new FormData();
    formData.append('video', file);
    const response = await api.post('/api/analyze/video', formData, {
        headers: {
            'Content-Type': 'multipart/form-data',
        },
    });
    return response.data;
};

export const analyzeRealtime = async (base64Frame) => {
    const response = await api.post('/api/analyze/realtime', { frame: base64Frame });
    return response.data;
};

export const fetchModelInfo = async () => {
    const response = await api.get('/api/model-info');
    return response.data;
};

export default api;
