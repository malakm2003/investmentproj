import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
    User, Mail, DollarSign, MapPin, TrendingUp, Home, MessageSquare,
    CreditCard, Settings, LogOut, Crown, CheckCircle2, XCircle, Lock
} from 'lucide-react'
import Navbar from './Navbar'
import Footer from './Footer'
import { authAPI } from '../services/auth'
import './ProfilePage.css'

const ProfilePage = () => {
    const [user, setUser] = useState(null)
    const [loading, setLoading] = useState(true)
    const [activeTab, setActiveTab] = useState('personal')
    const [savedListings, setSavedListings] = useState([])
    const [savedConversations, setSavedConversations] = useState([])
    const navigate = useNavigate()

    useEffect(() => {
        loadUserData()
    }, [])

    const loadUserData = async () => {
        try {
            const userData = await authAPI.getCurrentUser()
            setUser(userData)
            setSavedListings(userData.saved_listings || [])
            setSavedConversations(userData.saved_conversations || [])
        } catch (error) {
            console.error('Error loading user data:', error)
            // Redirect to login if not authenticated
            navigate('/login')
        } finally {
            setLoading(false)
        }
    }

    const handleLogout = () => {
        authAPI.logout()
        navigate('/')
    }

    const handleGetStarted = () => {
        navigate('/')
    }

    const handleUpgrade = () => {
        navigate('/checkout')
    }

    if (loading) {
        return (
            <div className="profile-page">
                <Navbar onGetStarted={handleGetStarted} />
                <div className="loading-state">Loading...</div>
                <Footer />
            </div>
        )
    }

    if (!user) {
        return null
    }

    return (
        <div className="profile-page">
            <Navbar onGetStarted={handleGetStarted} />

            <div className="profile-container">
                <div className="profile-header">
                    <div className="profile-avatar">
                        <User size={32} />
                    </div>
                    <div className="profile-info">
                        <h1>{user.name}</h1>
                        <p>{user.email}</p>
                        <div className="subscription-badge">
                            {user.subscription_tier === 'pro' ? (
                                <>
                                    <Crown size={16} />
                                    <span>Pro Member</span>
                                </>
                            ) : (
                                <>
                                    <span>Free Tier</span>
                                </>
                            )}
                        </div>
                    </div>
                </div>

                {/* Subscription Status Card */}
                <div className="subscription-card">
                    <div className="subscription-header">
                        <h2>Subscription Status</h2>
                        {user.subscription_tier === 'free' && (
                            <button className="btn-upgrade" onClick={handleUpgrade}>
                                Upgrade to Pro
                            </button>
                        )}
                    </div>
                    <div className="subscription-details">
                        <div className="subscription-tier">
                            <span className="tier-name">
                                {user.subscription_tier === 'pro' ? 'Pro Tier' : 'Free Tier'}
                            </span>
                            {user.subscription_tier === 'pro' ? (
                                <ul className="tier-features">
                                    <li><CheckCircle2 size={16} /> Unlimited queries</li>
                                    <li><CheckCircle2 size={16} /> Advanced reports</li>
                                    <li><CheckCircle2 size={16} /> Priority support</li>
                                </ul>
                            ) : (
                                <ul className="tier-features">
                                    <li><XCircle size={16} /> {user.queries_used} / {user.queries_limit} queries used</li>
                                    <li><XCircle size={16} /> Basic reports only</li>
                                    <li><XCircle size={16} /> Standard support</li>
                                </ul>
                            )}
                        </div>
                    </div>
                </div>

                {/* Tabs */}
                <div className="profile-tabs">
                    <button
                        className={`tab-button ${activeTab === 'personal' ? 'active' : ''}`}
                        onClick={() => setActiveTab('personal')}
                    >
                        <User size={18} />
                        Personal Info
                    </button>
                    <button
                        className={`tab-button ${activeTab === 'listings' ? 'active' : ''}`}
                        onClick={() => setActiveTab('listings')}
                    >
                        <Home size={18} />
                        Saved Listings ({savedListings.length})
                    </button>
                    <button
                        className={`tab-button ${activeTab === 'conversations' ? 'active' : ''}`}
                        onClick={() => setActiveTab('conversations')}
                    >
                        <MessageSquare size={18} />
                        Saved Conversations ({savedConversations.length})
                    </button>
                    <button
                        className={`tab-button ${activeTab === 'preferences' ? 'active' : ''}`}
                        onClick={() => setActiveTab('preferences')}
                    >
                        <Settings size={18} />
                        Investment Preferences
                    </button>
                    <button
                        className={`tab-button ${activeTab === 'billing' ? 'active' : ''}`}
                        onClick={() => setActiveTab('billing')}
                    >
                        <CreditCard size={18} />
                        Payment & Billing
                    </button>
                </div>

                {/* Tab Content */}
                <div className="tab-content">
                    {activeTab === 'personal' && (
                        <PersonalInfoTab user={user} onUpdate={loadUserData} />
                    )}
                    {activeTab === 'listings' && (
                        <SavedListingsTab listings={savedListings} />
                    )}
                    {activeTab === 'conversations' && (
                        <SavedConversationsTab conversations={savedConversations} />
                    )}
                    {activeTab === 'preferences' && (
                        <InvestmentPreferencesTab user={user} onUpdate={loadUserData} />
                    )}
                    {activeTab === 'billing' && (
                        <BillingTab user={user} onUpdate={loadUserData} />
                    )}
                </div>

                {/* Logout Button */}
                <div className="profile-actions">
                    <button className="btn-logout" onClick={handleLogout}>
                        <LogOut size={18} />
                        Logout
                    </button>
                </div>
            </div>

            <Footer />
        </div>
    )
}

// Personal Info Tab Component
const PersonalInfoTab = ({ user, onUpdate }) => {
    const [name, setName] = useState(user.name)
    const [saving, setSaving] = useState(false)
    const [showPasswordChange, setShowPasswordChange] = useState(false)
    const [currentPassword, setCurrentPassword] = useState('')
    const [newPassword, setNewPassword] = useState('')
    const [confirmPassword, setConfirmPassword] = useState('')
    const [passwordError, setPasswordError] = useState('')
    const [changingPassword, setChangingPassword] = useState(false)

    const handleSave = async () => {
        setSaving(true)
        try {
            await authAPI.updateUser({
                name
            })
            onUpdate()
            alert('Profile updated successfully!')
        } catch (error) {
            alert('Failed to update profile')
        } finally {
            setSaving(false)
        }
    }

    const handlePasswordChange = async () => {
        setPasswordError('')

        if (!currentPassword || !newPassword || !confirmPassword) {
            setPasswordError('All fields are required')
            return
        }

        if (newPassword.length < 8) {
            setPasswordError('Password must be at least 8 characters')
            return
        }

        if (newPassword !== confirmPassword) {
            setPasswordError('New passwords do not match')
            return
        }

        setChangingPassword(true)
        try {
            await authAPI.changePassword(currentPassword, newPassword)
            alert('Password changed successfully!')
            setShowPasswordChange(false)
            setCurrentPassword('')
            setNewPassword('')
            setConfirmPassword('')
            setPasswordError('')
        } catch (error) {
            setPasswordError(error.detail || error.message || 'Failed to change password')
        } finally {
            setChangingPassword(false)
        }
    }

    return (
        <div className="tab-panel">
            <h2>Personal Information</h2>
            <div className="form-section">
                <div className="form-group">
                    <label>
                        <User size={18} />
                        Full Name
                    </label>
                    <input
                        type="text"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        className="profile-input"
                    />
                </div>
                <div className="form-group">
                    <label>
                        <Mail size={18} />
                        Email
                    </label>
                    <input
                        type="email"
                        value={user.email}
                        disabled
                        className="profile-input"
                    />
                    <small>Email cannot be changed</small>
                </div>
                <button className="btn-save" onClick={handleSave} disabled={saving}>
                    {saving ? 'Saving...' : 'Save Changes'}
                </button>
            </div>

            {/* Password Change Section */}
            <div className="form-section" style={{ marginTop: '2rem', paddingTop: '2rem', borderTop: '1px solid var(--border-color)' }}>
                <h3>Change Password</h3>
                {!showPasswordChange ? (
                    <button
                        className="btn-secondary"
                        onClick={() => setShowPasswordChange(true)}
                    >
                        Change Password
                    </button>
                ) : (
                    <div>
                        <div className="form-group">
                            <label>
                                <Lock size={18} />
                                Current Password
                            </label>
                            <input
                                type="password"
                                value={currentPassword}
                                onChange={(e) => setCurrentPassword(e.target.value)}
                                className="profile-input"
                                placeholder="Enter current password"
                            />
                        </div>
                        <div className="form-group">
                            <label>
                                <Lock size={18} />
                                New Password
                            </label>
                            <input
                                type="password"
                                value={newPassword}
                                onChange={(e) => setNewPassword(e.target.value)}
                                className="profile-input"
                                placeholder="Enter new password (min 8 characters)"
                            />
                        </div>
                        <div className="form-group">
                            <label>
                                <Lock size={18} />
                                Confirm New Password
                            </label>
                            <input
                                type="password"
                                value={confirmPassword}
                                onChange={(e) => setConfirmPassword(e.target.value)}
                                className="profile-input"
                                placeholder="Confirm new password"
                            />
                        </div>
                        {passwordError && (
                            <div className="error-message" style={{ color: 'red', marginBottom: '1rem' }}>
                                {passwordError}
                            </div>
                        )}
                        <div style={{ display: 'flex', gap: '1rem' }}>
                            <button
                                className="btn-save"
                                onClick={handlePasswordChange}
                                disabled={changingPassword}
                            >
                                {changingPassword ? 'Changing...' : 'Change Password'}
                            </button>
                            <button
                                className="btn-secondary"
                                onClick={() => {
                                    setShowPasswordChange(false)
                                    setCurrentPassword('')
                                    setNewPassword('')
                                    setConfirmPassword('')
                                    setPasswordError('')
                                }}
                            >
                                Cancel
                            </button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}

// Saved Listings Tab Component
const SavedListingsTab = ({ listings }) => {
    return (
        <div className="tab-panel">
            <h2>Saved Listings</h2>
            {listings.length === 0 ? (
                <div className="empty-state">
                    <Home size={48} />
                    <p>No saved listings yet</p>
                    <a href="/map" className="btn-primary">Browse Properties</a>
                </div>
            ) : (
                <div className="listings-grid">
                    {listings.map((listing, index) => (
                        <div key={index} className="listing-card">
                            <h3>{listing.title || 'Property'}</h3>
                            <p>{listing.location || 'Location not specified'}</p>
                            <p className="listing-price">{listing.price || 'Price not available'}</p>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}

// Saved Conversations Tab Component
const SavedConversationsTab = ({ conversations }) => {
    return (
        <div className="tab-panel">
            <h2>Saved AI Conversations</h2>
            {conversations.length === 0 ? (
                <div className="empty-state">
                    <MessageSquare size={48} />
                    <p>No saved conversations yet</p>
                    <a href="/" className="btn-primary">Start a Conversation</a>
                </div>
            ) : (
                <div className="conversations-list">
                    {conversations.map((conv, index) => (
                        <div key={index} className="conversation-card">
                            <h3>{conv.query || 'Conversation'}</h3>
                            <p className="conversation-date">{conv.timestamp || 'No date'}</p>
                        </div>
                    ))}
                </div>
            )}
        </div>
    )
}

// Investment Preferences Tab Component
const InvestmentPreferencesTab = ({ user, onUpdate }) => {
    const [preferences, setPreferences] = useState({
        budget_min: user.budget_min || '',
        budget_max: user.budget_max || '',
        preferred_neighborhoods: user.preferred_neighborhoods || [],
        risk_tolerance: user.risk_tolerance || 'medium',
        investment_type: user.investment_type || 'any',
    })
    const [saving, setSaving] = useState(false)

    const neighborhoods = ['New Cairo', 'Zamalek', 'Maadi', 'Heliopolis', 'Nasr City', '6th October']

    const handleNeighborhoodToggle = (neighborhood) => {
        const current = preferences.preferred_neighborhoods
        const updated = current.includes(neighborhood)
            ? current.filter((n) => n !== neighborhood)
            : [...current, neighborhood]
        setPreferences({ ...preferences, preferred_neighborhoods: updated })
    }

    const handleSave = async () => {
        setSaving(true)
        try {
            await authAPI.updateUser(preferences)
            onUpdate()
            alert('Preferences updated successfully!')
        } catch (error) {
            alert('Failed to update preferences')
        } finally {
            setSaving(false)
        }
    }

    return (
        <div className="tab-panel">
            <h2>Investment Preferences</h2>
            <div className="form-section">
                <div className="form-group">
                    <label>
                        <DollarSign size={18} />
                        Budget Range (EGP)
                    </label>
                    <div className="range-inputs">
                        <input
                            type="number"
                            placeholder="Min"
                            value={preferences.budget_min || ''}
                            onChange={(e) =>
                                setPreferences({ ...preferences, budget_min: e.target.value ? parseInt(e.target.value) : null })
                            }
                            className="profile-input"
                        />
                        <span>to</span>
                        <input
                            type="number"
                            placeholder="Max"
                            value={preferences.budget_max || ''}
                            onChange={(e) =>
                                setPreferences({ ...preferences, budget_max: e.target.value ? parseInt(e.target.value) : null })
                            }
                            className="profile-input"
                        />
                    </div>
                </div>

                <div className="form-group">
                    <label>
                        <MapPin size={18} />
                        Preferred Neighborhoods
                    </label>
                    <div className="neighborhoods-grid">
                        {neighborhoods.map((neighborhood) => (
                            <label key={neighborhood} className="checkbox-label">
                                <input
                                    type="checkbox"
                                    checked={preferences.preferred_neighborhoods.includes(neighborhood)}
                                    onChange={() => handleNeighborhoodToggle(neighborhood)}
                                />
                                <span>{neighborhood}</span>
                            </label>
                        ))}
                    </div>
                </div>

                <div className="form-group">
                    <label>
                        <TrendingUp size={18} />
                        Risk Tolerance
                    </label>
                    <select
                        value={preferences.risk_tolerance}
                        onChange={(e) => setPreferences({ ...preferences, risk_tolerance: e.target.value })}
                        className="profile-input"
                    >
                        <option value="low">Low</option>
                        <option value="medium">Medium</option>
                        <option value="high">High</option>
                    </select>
                </div>

                <div className="form-group">
                    <label>
                        <Home size={18} />
                        Investment Type
                    </label>
                    <select
                        value={preferences.investment_type}
                        onChange={(e) => setPreferences({ ...preferences, investment_type: e.target.value })}
                        className="profile-input"
                    >
                        <option value="any">Any</option>
                        <option value="rental">Rental Income</option>
                        <option value="flip">Flipping</option>
                        <option value="long_term">Long-term Hold</option>
                    </select>
                </div>

                <button className="btn-save" onClick={handleSave} disabled={saving}>
                    {saving ? 'Saving...' : 'Save Preferences'}
                </button>
            </div>
        </div>
    )
}

// Billing Tab Component
const BillingTab = ({ user, onUpdate }) => {
    const [cancelling, setCancelling] = useState(false)

    const handleCancelSubscription = async () => {
        if (!window.confirm('Are you sure you want to cancel your subscription? You will be downgraded to the free tier.')) {
            return
        }

        setCancelling(true)
        try {
            await authAPI.cancelSubscription()
            alert('Subscription cancelled successfully. You have been downgraded to the free tier.')
            onUpdate()
        } catch (error) {
            alert(error.detail || error.message || 'Failed to cancel subscription')
        } finally {
            setCancelling(false)
        }
    }

    return (
        <div className="tab-panel">
            <h2>Payment & Billing</h2>
            <div className="billing-info">
                <div className="billing-card">
                    <h3>Current Plan</h3>
                    <p className="plan-name">{user.subscription_tier === 'pro' ? 'Pro' : 'Free'}</p>
                    {user.subscription_tier === 'pro' && (
                        <p className="plan-price">$29/month</p>
                    )}
                </div>
                {user.subscription_tier === 'free' && (
                    <div className="upgrade-prompt">
                        <p>Upgrade to Pro for unlimited queries and advanced features</p>
                        <a href="/checkout" className="btn-primary">Upgrade Now</a>
                    </div>
                )}
                {user.subscription_tier === 'pro' && (
                    <div className="cancel-subscription-section">
                        <h3>Cancel Subscription</h3>
                        <p>Cancel your subscription to downgrade to the free tier. You'll lose access to Pro features immediately.</p>
                        <button
                            className="btn-cancel-subscription"
                            onClick={handleCancelSubscription}
                            disabled={cancelling}
                        >
                            {cancelling ? 'Cancelling...' : 'Cancel Subscription'}
                        </button>
                    </div>
                )}
            </div>
        </div>
    )
}

export default ProfilePage

