import React from 'react'
import { ArrowRight } from 'lucide-react'
import './CTASection.css'

const CTASection = ({ onGetStarted }) => {
    return (
        <section className="cta-section">
            <div className="container">
                <div className="cta-content">
                    <h2 className="cta-title">Ready to find your next investment?</h2>
                    <p className="cta-subtitle">
                        Start your first query and discover undervalued properties in minutes
                    </p>
                    <button className="btn-cta-primary" onClick={onGetStarted}>
                        Start Your First Query
                        <ArrowRight size={20} />
                    </button>
                </div>
            </div>
        </section>
    )
}

export default CTASection

