import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { LogIn, Mail, Lock, ArrowRight } from 'lucide-react'
import { authAPI } from '../services/auth'
import Navbar from './Navbar'
import Footer from './Footer'
import './AuthPages.css'

const LoginPage = () => {
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)
    const navigate = useNavigate()

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            const response = await authAPI.login(email, password)
            // Ensure token is stored before navigation
            const token = localStorage.getItem('access_token')
            if (!token) {
                throw new Error('Token not stored after login')
            }
            console.log('Token verified before navigation:', token.substring(0, 20) + '...')
            // Small delay to ensure everything is set
            await new Promise(resolve => setTimeout(resolve, 100))
            navigate('/profile')
        } catch (err) {
            console.error('Login error:', err)
            // Handle different error formats
            let errorMessage = 'Invalid email or password'
            if (err?.detail) {
                errorMessage = err.detail
            } else if (err?.message) {
                errorMessage = err.message
            } else if (typeof err === 'string') {
                errorMessage = err
            } else if (err?.response?.data?.detail) {
                errorMessage = err.response.data.detail
            } else if (err?.response?.data?.message) {
                errorMessage = err.response.data.message
            }
            setError(errorMessage)
        } finally {
            setLoading(false)
        }
    }

    const handleGetStarted = () => {
        navigate('/')
    }

    return (
        <div className="auth-page">
            <Navbar onGetStarted={handleGetStarted} />
            <div className="auth-container">
                <div className="auth-card">
                    <div className="auth-header">
                        <div className="auth-icon">
                            <LogIn size={32} />
                        </div>
                        <h1>Welcome back</h1>
                        <p>Sign in to your account to continue</p>
                    </div>

                    <form onSubmit={handleSubmit} className="auth-form">
                        {error && <div className="auth-error">{error}</div>}

                        <div className="form-group">
                            <label>
                                <Mail size={18} />
                                Email
                            </label>
                            <input
                                type="email"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                placeholder="you@example.com"
                                required
                                className="auth-input"
                            />
                        </div>

                        <div className="form-group">
                            <label>
                                <Lock size={18} />
                                Password
                            </label>
                            <input
                                type="password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                placeholder="Enter your password"
                                required
                                className="auth-input"
                            />
                        </div>

                        <div className="form-options">
                            <Link to="/forgot-password" className="forgot-link">
                                Forgot password?
                            </Link>
                        </div>

                        <button type="submit" className="auth-button" disabled={loading}>
                            {loading ? 'Signing in...' : 'Sign In'}
                            <ArrowRight size={20} />
                        </button>
                    </form>

                    <div className="auth-footer">
                        <p>
                            Don't have an account?{' '}
                            <Link to="/signup" className="auth-link">
                                Sign up
                            </Link>
                        </p>
                    </div>
                </div>
            </div>
            <Footer />
        </div>
    )
}

export default LoginPage

