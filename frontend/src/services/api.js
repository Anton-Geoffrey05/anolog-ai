
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const getIncidents = async (params = {}) => {
  const response = await api.get("/incidents/", { params });
  return response.data.data;
};

export const getIncident = async (candidateId) => {
  const response = await api.get(`/incidents/${candidateId}`);
  return response.data.data;
};

export const getRCAReport = async (findingId) => {
  const response = await api.get(
    `/incidents/findings/${findingId}/report`
  );
  return response.data.data;
};

export default api;
