import React from 'react'
import { ArrowRight, Sparkles } from 'lucide-react'
import ChatWindow from './ChatWindow'
import SuggestedPrompts from './SuggestedPrompts'
import cairoLandscape from '../cairolandscape.jpg'
import './HeroSection.css'

const HeroSection = ({ query, setQuery, onSubmit, loading, error }) => {
    return (
        <section className="hero-section">
            {/* Hero Image Section - Full Width */}
            <div className="hero-image-section" style={{ backgroundImage: `url(${cairoLandscape})` }}>
                <div className="hero-badge">
                    <Sparkles size={16} />
                    <span>AI-Powered Investment Advisor</span>
                </div>

                {/* Bottom Row - Title/Subtitle on Left, CTA Buttons on Right */}
                <div className="hero-bottom-row">
                    {/* Left Bottom - Title and Subtitle */}
                    <div className="hero-title-overlay">
                        <h1 className="hero-title">
                            Let me help you reach your real-estate investment goals
                        </h1>
                        <p className="hero-subtitle">
                            Get data-driven valuations, yield estimates and actionable investment advice — instantly.
                        </p>
                    </div>

                    {/* Right Bottom - CTA Buttons */}
                    <div className="hero-cta-overlay">
                        <button className="btn-hero-primary" onClick={() => {
                            const chatInput = document.querySelector('.chat-input')
                            chatInput?.focus()
                            chatInput?.scrollIntoView({ behavior: 'smooth', block: 'center' })
                        }}>
                            Try for Free
                            <ArrowRight size={20} />
                        </button>
                        <button className="btn-hero-secondary">
                            Watch Demo
                        </button>
                    </div>
                </div>
            </div>

            <div className="hero-container">

                {/* Hero Visual - Chat Interface Preview */}
                <div className="hero-visual">
                    <div className="hero-chat-section">
                        <ChatWindow
                            query={query}
                            setQuery={setQuery}
                            onSubmit={onSubmit}
                            loading={loading}
                            error={error}
                        />
                        <SuggestedPrompts onPromptClick={(prompt) => {
                            setQuery(prompt)
                            onSubmit(prompt)
                        }} />
                    </div>
                </div>

                {/* Trust Indicators */}
                <div className="hero-trust">
                    <div className="trust-item">
                        <span className="trust-number">100+</span>
                        <span className="trust-label">Properties Analyzed</span>
                    </div>
                    <div className="trust-item">
                        <span className="trust-number">95%</span>
                        <span className="trust-label">Accuracy Rate</span>
                    </div>
                    <div className="trust-item">
                        <span className="trust-number">24/7</span>
                        <span className="trust-label">AI Advisor Available</span>
                    </div>
                </div>
            </div>
        </section>
    )
}

export default HeroSection

