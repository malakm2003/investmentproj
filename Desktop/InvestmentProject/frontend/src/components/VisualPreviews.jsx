import React from 'react'
import { ArrowRight } from 'lucide-react'
import './VisualPreviews.css'

const VisualPreviews = () => {
    const previews = [
        {
            title: 'AI Chat Advisor',
            description: 'Ask questions in natural language and get instant investment recommendations',
            visual: '💬',
            color: '#667eea',
        },
        {
            title: 'Property Valuation',
            description: 'See ML-predicted prices and identify underpriced opportunities',
            visual: '📊',
            color: '#10b981',
        },
        {
            title: 'ROI Calculator',
            description: 'Calculate rental yields, cap rates, and projected returns',
            visual: '💰',
            color: '#f59e0b',
        },
        {
            title: 'Investment Reports',
            description: 'Generate comprehensive analysis reports with actionable insights',
            visual: '📄',
            color: '#ef4444',
        },
    ]

    return (
        <section className="visual-previews-section" id="how-it-works">
            <div className="container">
                <div className="previews-header">
                    <h2 className="previews-title">See it in action</h2>
                    <p className="previews-subtitle">
                        Experience how our platform helps you make better investment decisions
                    </p>
                </div>

                <div className="previews-grid">
                    {previews.map((preview, index) => (
                        <div key={index} className="preview-card">
                            <div
                                className="preview-visual"
                                style={{ backgroundColor: `${preview.color}15` }}
                            >
                                <div className="preview-emoji">{preview.visual}</div>
                            </div>
                            <h3 className="preview-title">{preview.title}</h3>
                            <p className="preview-description">{preview.description}</p>
                        </div>
                    ))}
                </div>

                <div className="previews-cta">
                    <button className="btn-preview">
                        Explore All Features
                        <ArrowRight size={20} />
                    </button>
                </div>
            </div>
        </section>
    )
}

export default VisualPreviews

