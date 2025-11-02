import axios from 'axios';

const API_URL = 'http://localhost:3001';

/**
 * Fetches the latest sensor data from the backend API
 * @returns {Promise} Promise that resolves to sensor data object
 */
export const fetchLatestData = async () => {
  try {
    const response = await axios.get(`${API_URL}/api/data`);
    return response.data;
  } catch (error) {
    console.error('Error fetching sensor data:', error);
    throw error;
  }
};