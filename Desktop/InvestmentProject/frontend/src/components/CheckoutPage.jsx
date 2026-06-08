import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { CreditCard, Lock, CheckCircle2, Crown, ArrowLeft } from 'lucide-react'
import Navbar from './Navbar'
import Footer from './Footer'
import { authAPI } from '../services/auth'
import './CheckoutPage.css'

const CheckoutPage = () => {
    const [cardNumber, setCardNumber] = useState('')
    const [expiryDate, setExpiryDate] = useState('')
    const [cvv, setCvv] = useState('')
    const [cardName, setCardName] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const navigate = useNavigate()

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            // In a real app, you'd process payment through Stripe/PayPal/etc
            // For now, we'll just upgrade the subscription
            await authAPI.subscribeToPro()
            navigate('/profile?upgraded=true')
        } catch (err) {
            setError(err.detail || 'Failed to process payment. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    const handleGetStarted = () => {
        navigate('/')
    }

    return (
        <div className="checkout-page">
            <Navbar onGetStarted={handleGetStarted} />

            <div className="checkout-container">
                <div className="checkout-content">
                    {/* Plan Summary */}
                    <div className="plan-summary">
                        <div className="plan-header">
                            <div className="plan-icon">
                                <Crown size={32} />
                            </div>
                            <h1>Upgrade to Pro</h1>
                            <p className="plan-description">Unlock unlimited queries and advanced features</p>
                        </div>

                        <div className="plan-details">
                            <div className="price-section">
                                <span className="price-amount">$29</span>
                                <span className="price-period">/month</span>
                            </div>

                            <ul className="plan-features">
                                <li>
                                    <CheckCircle2 size={20} />
                                    <span>Unlimited queries per month</span>
                                </li>
                                <li>
                                    <CheckCircle2 size={20} />
                                    <span>Advanced investment reports</span>
                                </li>
                                <li>
                                    <CheckCircle2 size={20} />
                                    <span>Priority customer support</span>
                                </li>
                                <li>
                                    <CheckCircle2 size={20} />
                                    <span>Export data to PDF/CSV</span>
                                </li>
                                <li>
                                    <CheckCircle2 size={20} />
                                    <span>Early access to new features</span>
                                </li>
                            </ul>
                        </div>
                    </div>

                    {/* Payment Form */}
                    <div className="payment-form">
                        <div className="form-header">
                            <h2>Payment Information</h2>
                            <div className="secure-badge">
                                <Lock size={16} />
                                <span>Secure Payment</span>
                            </div>
                        </div>

                        <form onSubmit={handleSubmit}>
                            {error && <div className="payment-error">{error}</div>}

                            <div className="form-group">
                                <label>Cardholder Name</label>
                                <input
                                    type="text"
                                    value={cardName}
                                    onChange={(e) => setCardName(e.target.value)}
                                    placeholder="John Doe"
                                    required
                                    className="checkout-input"
                                />
                            </div>

                            <div className="form-group">
                                <label>Card Number</label>
                                <input
                                    type="text"
                                    value={cardNumber}
                                    onChange={(e) => setCardNumber(e.target.value.replace(/\s/g, '').slice(0, 16))}
                                    placeholder="1234 5678 9012 3456"
                                    required
                                    maxLength={19}
                                    className="checkout-input"
                                />
                            </div>

                            <div className="form-row">
                                <div className="form-group">
                                    <label>Expiry Date</label>
                                    <input
                                        type="text"
                                        value={expiryDate}
                                        onChange={(e) => {
                                            let value = e.target.value.replace(/\D/g, '')
                                            if (value.length >= 2) {
                                                value = value.slice(0, 2) + '/' + value.slice(2, 4)
                                            }
                                            setExpiryDate(value.slice(0, 5))
                                        }}
                                        placeholder="MM/YY"
                                        required
                                        maxLength={5}
                                        className="checkout-input"
                                    />
                                </div>

                                <div className="form-group">
                                    <label>CVV</label>
                                    <input
                                        type="text"
                                        value={cvv}
                                        onChange={(e) => setCvv(e.target.value.replace(/\D/g, '').slice(0, 3))}
                                        placeholder="123"
                                        required
                                        maxLength={3}
                                        className="checkout-input"
                                    />
                                </div>
                            </div>

                            <button type="submit" className="checkout-button" disabled={loading}>
                                {loading ? 'Processing...' : 'Subscribe to Pro'}
                                <CreditCard size={20} />
                            </button>
                        </form>

                        <div className="payment-footer">
                            <p>Your subscription will renew automatically. You can cancel anytime.</p>
                            <a href="/profile" className="back-link">
                                <ArrowLeft size={16} />
                                Back to Profile
                            </a>
                        </div>
                    </div>
                </div>
            </div>

            <Footer />
        </div>
    )
}

export default CheckoutPage

