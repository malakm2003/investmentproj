import axios from 'axios'

const API_BASE_URL = 'http://localhost:8001'

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 120000, // 120 seconds (2 minutes) timeout for LLM requests
})

// Separate API instance for auth requests with reasonable timeout
const authApi = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
    timeout: 30000, // 30 seconds timeout for auth requests (increased from 10s)
})

// Add request interceptor for logging (only for non-auth requests to reduce overhead)
api.interceptors.request.use(
    (config) => {
        if (!config.url?.includes('/auth/')) {
            console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
        }
        return config
    },
    (error) => {
        console.error('API Request Error:', error)
        return Promise.reject(error)
    }
)

// Add response interceptor for logging (only for non-auth requests)
api.interceptors.response.use(
    (response) => {
        if (!response.config.url?.includes('/auth/')) {
            console.log(`API Response: ${response.status} ${response.config.url}`)
        }
        return response
    },
    (error) => {
        console.error('API Response Error:', error.response?.status, error.response?.data)
        return Promise.reject(error)
    }
)

export const advisorAPI = {
    /**
     * Get investment recommendations
     * @param {Object} profile - User profile with query and optional filters
     * @returns {Promise} API response with recommendations
     */
    getRecommendations: async (profile) => {
        try {
            const response = await api.post('/advisor', profile)
            return response.data
        } catch (error) {
            console.error('API Error:', error)

            // Handle timeout specifically
            if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
                throw {
                    detail: 'Request timed out. The AI is processing your query, but it\'s taking longer than expected. Please try again or simplify your query.',
                    isTimeout: true
                }
            }

            // Handle network errors
            if (error.code === 'ERR_NETWORK' || error.message?.includes('Network Error')) {
                throw {
                    detail: 'Network error. Please check your connection and ensure the backend server is running.',
                    isNetworkError: true
                }
            }

            const errorMessage = error.response?.data?.detail || error.response?.data?.message || error.message || 'An error occurred'
            throw { detail: errorMessage }
        }
    },

    /**
     * Health check
     * @returns {Promise} Health status
     */
    healthCheck: async () => {
        try {
            const response = await api.get('/health')
            return response.data
        } catch (error) {
            console.error('Health check failed:', error)
            throw error
        }
    },
}

export const chatAPI = {
    /**
     * Create a new chat
     * @param {Object} chatData - Chat data with optional title
     * @returns {Promise} Created chat
     */
    createChat: async (chatData = {}) => {
        try {
            const response = await api.post('/chats', chatData)
            return response.data
        } catch (error) {
            console.error('Create chat error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Get all chats for the current user
     * @returns {Promise} Array of chats
     */
    getChats: async () => {
        try {
            const response = await api.get('/chats')
            return response.data
        } catch (error) {
            console.error('Get chats error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Get a specific chat with all messages
     * @param {number} chatId - Chat ID
     * @returns {Promise} Chat with messages
     */
    getChat: async (chatId) => {
        try {
            const response = await api.get(`/chats/${chatId}`)
            return response.data
        } catch (error) {
            console.error('Get chat error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Add a message to a chat
     * @param {number} chatId - Chat ID
     * @param {Object} messageData - Message data (content, role, metadata)
     * @returns {Promise} Created message
     */
    addMessage: async (chatId, messageData) => {
        try {
            const response = await api.post(`/chats/${chatId}/messages`, messageData)
            return response.data
        } catch (error) {
            console.error('Add message error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Delete a chat
     * @param {number} chatId - Chat ID
     * @returns {Promise} Success status
     */
    deleteChat: async (chatId) => {
        try {
            await api.delete(`/chats/${chatId}`)
            return { success: true }
        } catch (error) {
            console.error('Delete chat error:', error)
            throw error.response?.data || error.message
        }
    },
}

export { api, authApi }
export default api

