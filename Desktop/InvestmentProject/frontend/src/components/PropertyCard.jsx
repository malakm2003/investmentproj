import React from 'react'
import { MapPin, DollarSign, TrendingUp, CheckCircle2, Save, Tag } from 'lucide-react'
import './PropertyCard.css'

const PropertyCard = ({ property, isSelected, onSelect, onSave }) => {
    const getTagColor = (tag) => {
        switch (tag) {
            case 'Underpriced':
                return '#10b981' // green
            case 'Overpriced':
                return '#ef4444' // red
            case 'Fair':
                return '#f59e0b' // amber
            default:
                return '#6b7280' // gray
        }
    }

    const formatCurrency = (value) => {
        if (!value) return 'N/A'
        return new Intl.NumberFormat('en-EG', {
            style: 'currency',
            currency: 'EGP',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0,
        }).format(value)
    }

    return (
        <div
            className={`property-card ${isSelected ? 'selected' : ''}`}
            onClick={onSelect}
        >
            <div className="card-header">
                <div className="card-title-section">
                    <h3 className="card-title">{property.title}</h3>
                    <div className="card-location">
                        <MapPin size={14} />
                        <span>{property.location}</span>
                    </div>
                </div>
                <div className="card-actions">
                    <button
                        className="icon-btn"
                        onClick={(e) => {
                            e.stopPropagation()
                            onSave()
                        }}
                        title="Save property"
                    >
                        <Save size={18} />
                    </button>
                    <div
                        className={`select-indicator ${isSelected ? 'active' : ''}`}
                        onClick={(e) => e.stopPropagation()}
                    >
                        {isSelected && <CheckCircle2 size={20} />}
                    </div>
                </div>
            </div>

            <div className="card-content">
                {/* Price Section */}
                <div className="price-section">
                    <div className="price-main">
                        <DollarSign size={18} />
                        <span className="price-value">{property.price}</span>
                    </div>
                    {property.predicted_price && (
                        <div className="price-predicted">
                            Predicted: {formatCurrency(property.predicted_price)}
                        </div>
                    )}
                </div>

                {/* Tag */}
                {property.price_tag && (
                    <div
                        className="price-tag"
                        style={{ backgroundColor: getTagColor(property.price_tag) + '20', color: getTagColor(property.price_tag) }}
                    >
                        <Tag size={14} />
                        <span>{property.price_tag}</span>
                        {property.price_discount_percent && (
                            <span className="discount-badge">
                                {property.price_discount_percent > 0 ? '+' : ''}
                                {property.price_discount_percent.toFixed(1)}%
                            </span>
                        )}
                    </div>
                )}

                {/* Metrics Grid */}
                <div className="metrics-grid">
                    {property.roi_estimate && (
                        <div className="metric-item">
                            <TrendingUp size={16} />
                            <div>
                                <div className="metric-label">ROI</div>
                                <div className="metric-value">{property.roi_estimate.toFixed(1)}%</div>
                            </div>
                        </div>
                    )}
                    {property.estimated_cap_rate && (
                        <div className="metric-item">
                            <DollarSign size={16} />
                            <div>
                                <div className="metric-label">Cap Rate</div>
                                <div className="metric-value">{property.estimated_cap_rate.toFixed(2)}%</div>
                            </div>
                        </div>
                    )}
                    {property.price_per_sqm && (
                        <div className="metric-item">
                            <span className="metric-icon">㎡</span>
                            <div>
                                <div className="metric-label">Price/Sqm</div>
                                <div className="metric-value">{formatCurrency(property.price_per_sqm)}</div>
                            </div>
                        </div>
                    )}
                </div>

                {/* Property Details */}
                <div className="property-details">
                    {property.rooms && (
                        <span className="detail-badge">{property.rooms} rooms</span>
                    )}
                    {property.size && (
                        <span className="detail-badge">{property.size}</span>
                    )}
                    {property.estimated_annual_rent && (
                        <span className="detail-badge">
                            Rent: {formatCurrency(property.estimated_annual_rent)}/yr
                        </span>
                    )}
                </div>

                {/* Explanation */}
                {property.explanation && (
                    <div className="card-explanation">
                        <p>{property.explanation.substring(0, 150)}...</p>
                    </div>
                )}

                {/* Strengths & Risks */}
                {(property.strengths?.length > 0 || property.risks?.length > 0) && (
                    <div className="analysis-section">
                        {property.strengths?.length > 0 && (
                            <div className="strengths">
                                <strong>Strengths:</strong>
                                <ul>
                                    {property.strengths.slice(0, 3).map((strength, idx) => (
                                        <li key={idx}>{strength}</li>
                                    ))}
                                </ul>
                            </div>
                        )}
                        {property.risks?.length > 0 && (
                            <div className="risks">
                                <strong>Risks:</strong>
                                <ul>
                                    {property.risks.slice(0, 2).map((risk, idx) => (
                                        <li key={idx}>{risk}</li>
                                    ))}
                                </ul>
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    )
}

export default PropertyCard

