import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const api = {
  // Agency endpoints
  getAgencies: async () => {
    const response = await axios.get(`${API}/agency/list`);
    return response.data;
  },

  getAgencyTrust: async (agencyId) => {
    const response = await axios.get(`${API}/agency/${agencyId}/trust`);
    return response.data;
  },

  getAgencyDecisions: async (agencyId) => {
    const response = await axios.get(`${API}/agency/${agencyId}/decisions`);
    return response.data;
  },

  // Event endpoints
  createBookingEvent: async (eventData) => {
    const response = await axios.post(`${API}/events/booking`, eventData);
    return response.data;
  },

  // Simulation endpoint
  runSimulation: async (simulationData) => {
    const response = await axios.post(`${API}/simulate`, simulationData);
    return response.data;
  },
};
