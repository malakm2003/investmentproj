import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Mail, ArrowRight, ArrowLeft } from 'lucide-react'
import { authAPI } from '../services/auth'
import Navbar from './Navbar'
import Footer from './Footer'
import './AuthPages.css'

const ForgotPasswordPage = () => {
    const [email, setEmail] = useState('')
    const [message, setMessage] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)
    const navigate = useNavigate()

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        setMessage('')
        setLoading(true)

        try {
            await authAPI.resetPassword(email)
            setMessage('If the email exists, a password reset link has been sent.')
        } catch (err) {
            setError(err.detail || 'Failed to send reset email')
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
                            <Mail size={32} />
                        </div>
                        <h1>Reset your password</h1>
                        <p>Enter your email and we'll send you a reset link</p>
                    </div>

                    <form onSubmit={handleSubmit} className="auth-form">
                        {error && <div className="auth-error">{error}</div>}
                        {message && <div className="auth-success">{message}</div>}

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

                        <button type="submit" className="auth-button" disabled={loading}>
                            {loading ? 'Sending...' : 'Send Reset Link'}
                            <ArrowRight size={20} />
                        </button>
                    </form>

                    <div className="auth-footer">
                        <Link to="/login" className="auth-link back-link">
                            <ArrowLeft size={16} />
                            Back to Sign In
                        </Link>
                    </div>
                </div>
            </div>
            <Footer />
        </div>
    )
}

export default ForgotPasswordPage

