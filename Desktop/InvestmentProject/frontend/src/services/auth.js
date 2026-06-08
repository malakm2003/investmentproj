import { api, authApi } from './api'

// Add token to requests if available
api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
        config.headers.Authorization = `Bearer ${token}`
        console.log('[API] Adding Authorization header with token:', token.substring(0, 20) + '...')
    } else {
        console.log('[API] No token found in localStorage')
    }
    return config
}, (error) => {
    console.error('[API] Request interceptor error:', error)
    return Promise.reject(error)
})

export const authAPI = {
    /**
     * Sign up a new user
     */
    signup: async (email, name, password) => {
        try {
            const response = await authApi.post('/auth/signup', {
                email,
                name,
                password
            })
            if (response.data.access_token) {
                localStorage.setItem('access_token', response.data.access_token)
                localStorage.setItem('user', JSON.stringify(response.data.user))
            }
            return response.data
        } catch (error) {
            console.error('Signup Error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Login user
     */
    login: async (email, password) => {
        try {
            console.log('Attempting login with email:', email)
            const response = await authApi.post(
                '/auth/login',
                new URLSearchParams({
                    username: email,
                    password: password
                }),
                {
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    }
                }
            )
            console.log('Login response:', response.data)
            if (response.data.access_token) {
                localStorage.setItem('access_token', response.data.access_token)
                localStorage.setItem('user', JSON.stringify(response.data.user))
                console.log('Token stored in localStorage:', response.data.access_token.substring(0, 20) + '...')
                console.log('User stored in localStorage:', response.data.user)
            } else {
                console.error('No access_token in response:', response.data)
            }
            console.log('Login successful')
            return response.data
        } catch (error) {
            console.error('Login Error:', error)
            console.error('Error response:', error.response?.data)
            console.error('Error status:', error.response?.status)

            // Handle timeout specifically
            if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
                throw {
                    detail: 'Login request timed out. Please check your connection and try again.',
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

            // Return error in a consistent format
            const errorData = error.response?.data || { detail: error.message || 'Login failed' }
            throw errorData
        }
    },

    /**
     * Get current user info
     */
    getCurrentUser: async () => {
        try {
            const token = localStorage.getItem('access_token')
            console.log('[getCurrentUser] Token from localStorage:', token ? token.substring(0, 20) + '...' : 'NOT FOUND')
            const response = await api.get('/auth/me')
            console.log('[getCurrentUser] Success:', response.data)
            localStorage.setItem('user', JSON.stringify(response.data))
            return response.data
        } catch (error) {
            console.error('Get User Error:', error)
            console.error('Error response:', error.response)
            console.error('Error status:', error.response?.status)
            console.error('Error data:', error.response?.data)
            throw error.response?.data || error.message
        }
    },

    /**
     * Update user info
     */
    updateUser: async (userData) => {
        try {
            const response = await api.put('/auth/me', userData)
            localStorage.setItem('user', JSON.stringify(response.data))
            return response.data
        } catch (error) {
            console.error('Update User Error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Subscribe to Pro
     */
    subscribeToPro: async () => {
        try {
            const response = await api.post('/auth/subscribe')
            // Refresh user data
            const userData = await authAPI.getCurrentUser()
            return { ...response.data, user: userData }
        } catch (error) {
            console.error('Subscribe Error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Request password reset
     */
    resetPassword: async (email) => {
        try {
            const response = await api.post('/auth/reset-password', null, {
                params: { email },
            })
            return response.data
        } catch (error) {
            console.error('Reset Password Error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Change password
     */
    changePassword: async (currentPassword, newPassword) => {
        try {
            const response = await authApi.post('/auth/change-password', {
                current_password: currentPassword,
                new_password: newPassword
            })
            return response.data
        } catch (error) {
            console.error('Change Password Error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Cancel subscription
     */
    cancelSubscription: async () => {
        try {
            const response = await authApi.post('/auth/cancel-subscription')
            // Refresh user data
            const userData = await authAPI.getCurrentUser()
            return { ...response.data, user: userData }
        } catch (error) {
            console.error('Cancel Subscription Error:', error)
            throw error.response?.data || error.message
        }
    },

    /**
     * Logout
     */
    logout: () => {
        localStorage.removeItem('access_token')
        localStorage.removeItem('user')
    },

    /**
     * Check if user is authenticated
     */
    isAuthenticated: () => {
        return !!localStorage.getItem('access_token')
    },

    /**
     * Get stored user data
     */
    getStoredUser: () => {
        const userStr = localStorage.getItem('user')
        return userStr ? JSON.parse(userStr) : null
    },
}

