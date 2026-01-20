import axios from "axios"

const API_BASE_URL = "http://localhost:8000";

export const askQuestion = async(question) => {
    const response = await axios.post(`${API_BASE_URL}/ask`, {
        question: question,
    });

    return response.data;
}