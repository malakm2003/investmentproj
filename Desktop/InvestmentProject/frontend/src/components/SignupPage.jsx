import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { UserPlus, Mail, Lock, User, CheckCircle2, XCircle, Crown, ArrowRight } from 'lucide-react'
import { authAPI } from '../services/auth'
import Navbar from './Navbar'
import Footer from './Footer'
import './AuthPages.css'
import './SignupPage.css'

const SignupPage = () => {
    const [name, setName] = useState('')
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [confirmPassword, setConfirmPassword] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)
    const navigate = useNavigate()

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')

        if (password !== confirmPassword) {
            setError('Passwords do not match')
            return
        }

        if (password.length < 8) {
            setError('Password must be at least 8 characters')
            return
        }

        // Check password length for bcrypt (72 bytes max)
        if (password.length > 72) {
            setError('Password must be 72 characters or less')
            return
        }

        setLoading(true)

        try {
            console.log('Attempting signup...')
            const response = await authAPI.signup(email, name, password)
            console.log('Signup successful:', response)
            // Dispatch custom event to update navbar
            window.dispatchEvent(new Event('auth-state-changed'))
            // Redirect to home page after successful signup
            navigate('/')
        } catch (err) {
            console.error('Signup error:', err)
            const errorMsg = err.detail || err.message || 'Failed to create account. Email may already be registered.'
            setError(errorMsg)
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
            <div className="signup-container">
                <div className="signup-content">
                    {/* Left Side - Signup Form */}
                    <div className="signup-form-section">
                        <div className="auth-card">
                            <div className="auth-header">
                                <div className="auth-icon">
                                    <UserPlus size={32} />
                                </div>
                                <h1>Create your account</h1>
                                <p>Start your real estate investment journey today</p>
                            </div>

                            <form onSubmit={handleSubmit} className="auth-form">
                                {error && <div className="auth-error">{error}</div>}

                                <div className="form-group">
                                    <label>
                                        <User size={18} />
                                        Full Name
                                    </label>
                                    <input
                                        type="text"
                                        value={name}
                                        onChange={(e) => setName(e.target.value)}
                                        placeholder="John Doe"
                                        required
                                        className="auth-input"
                                    />
                                </div>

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
                                        placeholder="At least 8 characters"
                                        required
                                        minLength={8}
                                        maxLength={72}
                                        className="auth-input"
                                    />
                                </div>

                                <div className="form-group">
                                    <label>
                                        <Lock size={18} />
                                        Confirm Password
                                    </label>
                                    <input
                                        type="password"
                                        value={confirmPassword}
                                        onChange={(e) => setConfirmPassword(e.target.value)}
                                        placeholder="Confirm your password"
                                        required
                                        className="auth-input"
                                    />
                                </div>

                                <button type="submit" className="auth-button" disabled={loading}>
                                    {loading ? 'Creating account...' : 'Create Account'}
                                    <ArrowRight size={20} />
                                </button>
                            </form>

                            <div className="auth-footer">
                                <p>
                                    Already have an account?{' '}
                                    <Link to="/login" className="auth-link">
                                        Sign in
                                    </Link>
                                </p>
                            </div>
                        </div>
                    </div>

                    {/* Right Side - Plan Comparison */}
                    <div className="plan-comparison-section">
                        <div className="plan-comparison-card">
                            <h2>Choose Your Plan</h2>
                            <p className="plan-subtitle">Start free, upgrade anytime</p>

                            <div className="plans-grid">
                                {/* Free Plan */}
                                <div className="plan-card free-plan">
                                    <div className="plan-header">
                                        <h3>Free</h3>
                                        <div className="plan-price">
                                            <span className="price-amount">$0</span>
                                            <span className="price-period">/month</span>
                                        </div>
                                    </div>
                                    <ul className="plan-features">
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>10 queries per month</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Basic property recommendations</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Access to map and calculator</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Standard support</span>
                                        </li>
                                        <li>
                                            <XCircle size={18} />
                                            <span className="disabled">Advanced reports</span>
                                        </li>
                                        <li>
                                            <XCircle size={18} />
                                            <span className="disabled">Priority support</span>
                                        </li>
                                    </ul>
                                </div>

                                {/* Pro Plan */}
                                <div className="plan-card pro-plan">
                                    <div className="plan-badge">
                                        <Crown size={16} />
                                        <span>Most Popular</span>
                                    </div>
                                    <div className="plan-header">
                                        <h3>Pro</h3>
                                        <div className="plan-price">
                                            <span className="price-amount">$29</span>
                                            <span className="price-period">/month</span>
                                        </div>
                                    </div>
                                    <ul className="plan-features">
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Unlimited queries</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Advanced AI recommendations</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Full access to all features</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Advanced investment reports</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Priority customer support</span>
                                        </li>
                                        <li>
                                            <CheckCircle2 size={18} />
                                            <span>Export data to PDF/CSV</span>
                                        </li>
                                    </ul>
                                </div>
                            </div>

                            <div className="plan-note">
                                <p>💡 You can upgrade to Pro anytime from your profile</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <Footer />
        </div>
    )
}

export default SignupPage
