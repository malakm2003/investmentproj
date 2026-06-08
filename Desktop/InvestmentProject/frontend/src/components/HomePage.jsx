import React, { useState, useEffect, useRef } from 'react'
import { advisorAPI } from '../services/api'
import ChatWindow from './ChatWindow'
import PropertyCard from './PropertyCard'
import HeroSection from './HeroSection'
import FeaturesSection from './FeaturesSection'
import PlansSection from './PlansSection'
import CTASection from './CTASection'
import Footer from './Footer'
import Navbar from './Navbar'
import './HomePage.css'

const HomePage = () => {
    const [query, setQuery] = useState('')
    const [loading, setLoading] = useState(false)
    const [recommendations, setRecommendations] = useState([])
    const [error, setError] = useState(null)
    const [showResults, setShowResults] = useState(false)
    const resultsRef = useRef(null)

    const handleSubmit = async (userQuery) => {
        if (!userQuery.trim()) return

        setLoading(true)
        setError(null)
        setRecommendations([])
        setShowResults(false)

        try {
            const profile = {
                query: userQuery,
            }

            console.log('Sending request to API:', profile)
            const response = await advisorAPI.getRecommendations(profile)
            console.log('API Response:', response)

            if (response.success) {
                setRecommendations(response.recommendations || [])
                setShowResults(true)
                // Scroll to results
                setTimeout(() => {
                    resultsRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
                }, 100)
            } else {
                setError(response.message || 'Failed to get recommendations')
            }
        } catch (err) {
            console.error('Error details:', err)
            let errorMsg = err.detail || err.message || 'An error occurred. Please try again.'

            // Special handling for timeout
            if (err.isTimeout) {
                errorMsg = '⏱️ ' + errorMsg + ' The request may still be processing on the server.'
            } else if (err.isNetworkError) {
                errorMsg = '🌐 ' + errorMsg
            } else {
                errorMsg = '⚠️ ' + errorMsg + ' This may take up to 2 minutes for complex queries.'
            }

            setError(errorMsg)
        }
    }

    const handleGetStarted = () => {
        // Scroll to hero chat section
        setTimeout(() => {
            const heroChat = document.querySelector('.hero-chat-section')
            heroChat?.scrollIntoView({ behavior: 'smooth', block: 'center' })
            const chatInput = document.querySelector('.chat-input')
            chatInput?.focus()
        }, 100)
    }

    return (
        <div className="home-page">
            <Navbar onGetStarted={handleGetStarted} />

            {/* Hero Section */}
            <HeroSection
                query={query}
                setQuery={setQuery}
                onSubmit={handleSubmit}
                loading={loading}
                error={error}
            />

            {/* Features Section */}
            <FeaturesSection />

            {/* Plans Section */}
            <PlansSection />

            {/* Results Section (shown after query) */}
            {showResults && recommendations.length > 0 && (
                <div className="results-section" ref={resultsRef}>
                    <div className="container">
                        <div className="results-header">
                            <h2>Your Investment Recommendations</h2>
                            <p className="results-subtitle">
                                Based on your criteria, we found {recommendations.length} properties
                            </p>
                        </div>

                        <div className="property-grid">
                            {recommendations.map((property, index) => (
                                <PropertyCard
                                    key={property.property_id || index}
                                    property={property}
                                    isSelected={false}
                                    onSelect={() => { }}
                                    onSave={() => { }}
                                />
                            ))}
                        </div>
                    </div>
                </div>
            )}

            {/* Error Message */}
            {error && (
                <div className="error-section">
                    <div className="container">
                        <div className="error-message">
                            <p>{error}</p>
                        </div>
                    </div>
                </div>
            )}

            {/* Secondary CTA */}
            {!showResults && <CTASection onGetStarted={handleGetStarted} />}

            {/* Footer */}
            <Footer />
        </div>
    )
}

export default HomePage
