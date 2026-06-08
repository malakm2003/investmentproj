import React from 'react'
import { TrendingUp, Tag, MapPin, Calculator, FileText } from 'lucide-react'
import './FeaturesSection.css'

const FeaturesSection = () => {
    const features = [
        {
            icon: <Tag size={32} />,
            title: 'AI-Powered Valuation & Tagging',
            description: 'Get instant property valuations with ML predictions. Automatically identify underpriced, overpriced, and fair-value properties.',
        },
        {
            icon: <TrendingUp size={32} />,
            title: 'Smart Recommendations',
            description: 'Receive personalized property recommendations based on your investment goals, budget, and risk tolerance.',
        },
        {
            icon: <MapPin size={32} />,
            title: 'Market Comps & Location Insights',
            description: 'Browse properties on an interactive map with comparable listings and neighborhood market analysis.',
        },
        {
            icon: <Calculator size={32} />,
            title: 'Rental Yield & ROI Calculator',
            description: 'Calculate potential returns, cap rates, and cash flow projections for any property instantly.',
        },
        {
            icon: <FileText size={32} />,
            title: 'Investment Reports',
            description: 'Generate comprehensive investment reports with detailed analysis, risk assessment, and actionable next steps.',
        },
    ]

    return (
        <section className="features-section" id="features">
            <div className="container">
                <div className="features-header">
                    <h2 className="features-title">Everything you need to make smarter investments</h2>
                    <p className="features-subtitle">
                        Our AI-powered platform combines data science, market intelligence, and expert analysis
                        to help you find the best real estate opportunities.
                    </p>
                </div>

                <div className="features-grid">
                    {features.map((feature, index) => (
                        <div key={index} className="feature-card">
                            <div className="feature-icon">{feature.icon}</div>
                            <h3 className="feature-title">{feature.title}</h3>
                            <p className="feature-description">{feature.description}</p>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    )
}

export default FeaturesSection

