import React from 'react'
import { useNavigate } from 'react-router-dom'
import { CheckCircle2, XCircle, Crown, ArrowRight } from 'lucide-react'
import './PlansSection.css'

const PlansSection = () => {
    const navigate = useNavigate()

    const plans = [
        {
            name: 'Free',
            price: '$0',
            period: '/month',
            tier: 'free',
            features: [
                { text: '10 queries per month', included: true },
                { text: 'Basic property recommendations', included: true },
                { text: 'Access to map and calculator', included: true },
                { text: 'Standard support', included: true },
                { text: 'Advanced reports', included: false },
                { text: 'Priority support', included: false },
            ],
            buttonText: 'Get Started Free',
            buttonAction: () => navigate('/signup'),
        },
        {
            name: 'Pro',
            price: '$29',
            period: '/month',
            tier: 'pro',
            popular: true,
            features: [
                { text: 'Unlimited queries', included: true },
                { text: 'Advanced AI recommendations', included: true },
                { text: 'Full access to all features', included: true },
                { text: 'Advanced investment reports', included: true },
                { text: 'Priority customer support', included: true },
                { text: 'Export data to PDF/CSV', included: true },
            ],
            buttonText: 'Upgrade to Pro',
            buttonAction: () => navigate('/checkout'),
        },
    ]

    return (
        <section className="plans-section" id="pricing">
            <div className="container">
                <div className="plans-header">
                    <h2 className="plans-title">Explore our plans</h2>
                    <p className="plans-subtitle">
                        Choose the plan that fits your investment needs. Start free and upgrade anytime.
                    </p>
                </div>

                <div className="plans-grid">
                    {plans.map((plan, index) => (
                        <div
                            key={index}
                            className={`plan-card ${plan.tier}-plan ${plan.popular ? 'popular' : ''}`}
                        >
                            {plan.popular && (
                                <div className="plan-badge">
                                    <Crown size={16} />
                                    <span>Most Popular</span>
                                </div>
                            )}
                            <div className="plan-header">
                                <h3 className="plan-name">{plan.name}</h3>
                                <div className="plan-price">
                                    <span className="price-amount">{plan.price}</span>
                                    <span className="price-period">{plan.period}</span>
                                </div>
                            </div>
                            <ul className="plan-features">
                                {plan.features.map((feature, idx) => (
                                    <li key={idx} className={feature.included ? 'included' : 'excluded'}>
                                        {feature.included ? (
                                            <CheckCircle2 size={18} />
                                        ) : (
                                            <XCircle size={18} />
                                        )}
                                        <span className={feature.included ? '' : 'disabled'}>
                                            {feature.text}
                                        </span>
                                    </li>
                                ))}
                            </ul>
                            <button
                                className={`plan-button ${plan.tier === 'pro' ? 'btn-pro' : 'btn-free'}`}
                                onClick={plan.buttonAction}
                            >
                                {plan.buttonText}
                                <ArrowRight size={18} />
                            </button>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    )
}

export default PlansSection





