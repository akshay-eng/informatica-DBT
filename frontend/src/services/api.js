import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Upload and convert XML file to DBT models
 * @param {File} file - XML file to upload
 * @param {Object} options - Conversion options
 * @returns {Promise} - Conversion response
 */
export const convertXMLFile = async (file, options = {}) => {
  const formData = new FormData();
  formData.append('file', file);

  const params = new URLSearchParams();
  if (options.flavor) params.append('flavor', options.flavor);
  if (options.skip_llm !== undefined) params.append('skip_llm', options.skip_llm);
  if (options.llm_model) params.append('llm_model', options.llm_model);
  if (options.llm_provider) params.append('llm_provider', options.llm_provider);
  if (options.target_platform) params.append('target_platform', options.target_platform);

  const response = await api.post(`/convert?${params.toString()}`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

/**
 * Download conversion results as zip
 * @param {string} jobId - Job ID from conversion
 * @returns {Promise} - Blob response
 */
export const downloadResults = async (jobId) => {
  const response = await api.get(`/download/${jobId}`, {
    responseType: 'blob',
  });
  return response.data;
};

/**
 * Clean up job files
 * @param {string} jobId - Job ID to clean up
 * @returns {Promise}
 */
export const cleanupJob = async (jobId) => {
  const response = await api.delete(`/cleanup/${jobId}`);
  return response.data;
};

/**
 * Health check
 * @returns {Promise}
 */
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

/**
 * Get API info
 * @returns {Promise}
 */
export const getApiInfo = async () => {
  const response = await api.get('/');
  return response.data;
};

/**
 * List all model files for a job
 * @param {string} jobId - Job ID
 * @returns {Promise} - List of models
 */
export const listModels = async (jobId) => {
  const response = await api.get(`/job/${jobId}/models`);
  return response.data;
};

/**
 * Read file content from the generated models
 * @param {string} jobId - Job ID
 * @param {string} filePath - Path to the file (e.g., "models/stg_example.sql")
 * @returns {Promise<object>} - File content object
 */
export const readModelFile = async (jobId, filePath) => {
  try {
    const response = await api.get(`/job/${jobId}/file`, {
      params: { file_path: filePath },
    });
    return response.data;
  } catch (error) {
    console.error('Error reading model file:', error);
    throw error;
  }
};

export default api;
