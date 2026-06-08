import React, { useState, useEffect } from 'react'
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import { MapPin, TrendingUp, DollarSign, Home, Filter, X } from 'lucide-react'
import L from 'leaflet'
import Navbar from './Navbar'
import Footer from './Footer'
import { advisorAPI } from '../services/api'
import 'leaflet/dist/leaflet.css'
import './MapPage.css'

// Fix for default marker icons in React-Leaflet
delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
})

const MapPage = () => {
    const [properties, setProperties] = useState([])
    const [selectedProperty, setSelectedProperty] = useState(null)
    const [comparables, setComparables] = useState([])
    const [filters, setFilters] = useState({
        priceMin: null,
        priceMax: null,
        rooms: null,
        neighborhoods: [],
        undervaluedOnly: false,
        minYield: null,
    })
    const [showFilters, setShowFilters] = useState(true)
    const [loading, setLoading] = useState(false)

    useEffect(() => {
        loadProperties()
    }, [filters])

    const loadProperties = async () => {
        setLoading(true)
        try {
            const query = buildQueryFromFilters()
            console.log('Loading properties with query:', query)
            const response = await advisorAPI.getRecommendations({ query })
            console.log('Properties loaded:', response)
            if (response.success) {
                setProperties(response.recommendations || [])
            } else {
                console.error('Failed to load properties:', response.message)
            }
        } catch (error) {
            console.error('Error loading properties:', error)
            alert(`Error: ${error.detail || error.message || 'Failed to load properties'}`)
        } finally {
            setLoading(false)
        }
    }

    const buildQueryFromFilters = () => {
        const parts = []
        if (filters.priceMin || filters.priceMax) {
            if (filters.priceMin && filters.priceMax) {
                parts.push(`between ${filters.priceMin / 1000000}M and ${filters.priceMax / 1000000}M EGP`)
            } else if (filters.priceMax) {
                parts.push(`under ${filters.priceMax / 1000000}M EGP`)
            } else if (filters.priceMin) {
                parts.push(`over ${filters.priceMin / 1000000}M EGP`)
            }
        }
        if (filters.rooms) {
            parts.push(`${filters.rooms} bedroom`)
        }
        if (filters.neighborhoods.length > 0) {
            parts.push(`in ${filters.neighborhoods.join(', ')}`)
        }
        if (filters.undervaluedOnly) {
            parts.push('underpriced properties')
        }
        return parts.join(' ') || 'properties for sale'
    }

    const handlePropertyClick = (property) => {
        setSelectedProperty(property)
        // Load comparables for this property
        loadComparables(property)
    }

    const loadComparables = async (property) => {
        try {
            const query = `similar properties to ${property.location} around ${property.price}`
            console.log('Loading comparables with query:', query)
            const response = await advisorAPI.getRecommendations({ query })
            if (response.success) {
                // Get top 5 similar properties (excluding the selected one)
                const comps = response.recommendations
                    .filter((p) => p.property_id !== property.property_id)
                    .slice(0, 5)
                setComparables(comps)
            }
        } catch (error) {
            console.error('Error loading comparables:', error)
        }
    }

    const getPinColor = (tag) => {
        switch (tag) {
            case 'Underpriced':
                return '#10b981' // green
            case 'Overpriced':
                return '#ef4444' // red
            case 'Fair':
                return '#f59e0b' // yellow
            default:
                return '#6b7280' // gray
        }
    }

    const handleGetStarted = () => {
        window.location.href = '/'
    }

    return (
        <div className="map-page">
            <Navbar onGetStarted={handleGetStarted} />

            <div className="map-container">
                {/* Filters Panel */}
                <div className={`filters-panel ${showFilters ? 'open' : 'closed'}`}>
                    <div className="filters-header">
                        <h2>
                            <Filter size={20} />
                            Filters
                        </h2>
                        <button className="close-filters" onClick={() => setShowFilters(false)}>
                            <X size={20} />
                        </button>
                    </div>

                    <div className="filters-content">
                        <div className="filter-group">
                            <label>Price Range (EGP)</label>
                            <div className="range-inputs">
                                <input
                                    type="number"
                                    placeholder="Min"
                                    value={filters.priceMin || ''}
                                    onChange={(e) =>
                                        setFilters({ ...filters, priceMin: e.target.value ? parseFloat(e.target.value) : null })
                                    }
                                    className="filter-input"
                                />
                                <span>to</span>
                                <input
                                    type="number"
                                    placeholder="Max"
                                    value={filters.priceMax || ''}
                                    onChange={(e) =>
                                        setFilters({ ...filters, priceMax: e.target.value ? parseFloat(e.target.value) : null })
                                    }
                                    className="filter-input"
                                />
                            </div>
                        </div>

                        <div className="filter-group">
                            <label>Rooms</label>
                            <select
                                value={filters.rooms || ''}
                                onChange={(e) => setFilters({ ...filters, rooms: e.target.value ? parseInt(e.target.value) : null })}
                                className="filter-select"
                            >
                                <option value="">Any</option>
                                <option value="1">1</option>
                                <option value="2">2</option>
                                <option value="3">3</option>
                                <option value="4">4+</option>
                            </select>
                        </div>

                        <div className="filter-group">
                            <label>Neighborhoods</label>
                            <div className="neighborhoods-checkboxes">
                                {['New Cairo', 'Zamalek', 'Maadi', 'Heliopolis', 'Nasr City', '6th October'].map((neighborhood) => (
                                    <label key={neighborhood} className="checkbox-label">
                                        <input
                                            type="checkbox"
                                            checked={filters.neighborhoods.includes(neighborhood)}
                                            onChange={(e) => {
                                                const updated = e.target.checked
                                                    ? [...filters.neighborhoods, neighborhood]
                                                    : filters.neighborhoods.filter((n) => n !== neighborhood)
                                                setFilters({ ...filters, neighborhoods: updated })
                                            }}
                                        />
                                        <span>{neighborhood}</span>
                                    </label>
                                ))}
                            </div>
                        </div>

                        <div className="filter-group">
                            <label className="checkbox-label">
                                <input
                                    type="checkbox"
                                    checked={filters.undervaluedOnly}
                                    onChange={(e) => setFilters({ ...filters, undervaluedOnly: e.target.checked })}
                                />
                                <span>Undervalued only</span>
                            </label>
                        </div>

                        <div className="filter-group">
                            <label>Min Rental Yield (%)</label>
                            <input
                                type="number"
                                placeholder="e.g., 5"
                                value={filters.minYield || ''}
                                onChange={(e) =>
                                    setFilters({ ...filters, minYield: e.target.value ? parseFloat(e.target.value) : null })
                                }
                                className="filter-input"
                                step="0.1"
                            />
                        </div>

                        <button className="btn-apply-filters" onClick={loadProperties}>
                            Apply Filters
                        </button>
                    </div>
                </div>

                {/* Map Area */}
                <div className="map-area">
                    {!showFilters && (
                        <button className="show-filters-btn" onClick={() => setShowFilters(true)}>
                            <Filter size={20} />
                            Filters
                        </button>
                    )}

                    {/* Interactive Map */}
                    <div className="map-visualization">
                        {loading ? (
                            <div className="map-loading">Loading properties...</div>
                        ) : properties.length > 0 ? (
                            <MapContainer
                                center={[30.0444, 31.2357]} // Cairo coordinates
                                zoom={11}
                                style={{ height: '100%', width: '100%' }}
                            >
                                <TileLayer
                                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                />
                                {properties.map((property, index) => {
                                    const color = getPinColor(property.price_tag)
                                    // Use property coordinates if available, otherwise generate stable coordinates around Cairo
                                    // Use index to create stable positions
                                    const stableOffset = (index * 0.015) % 0.1
                                    const lat = property.latitude || (30.0444 + (index % 7 - 3) * 0.015)
                                    const lng = property.longitude || (31.2357 + (Math.floor(index / 7) - 2) * 0.015)

                                    // Create custom icon with color
                                    const customIcon = L.divIcon({
                                        className: 'custom-marker',
                                        html: `<div style="background-color: ${color}; width: 30px; height: 30px; border-radius: 50% 50% 50% 0; transform: rotate(-45deg); display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 8px rgba(0,0,0,0.3); cursor: pointer;">
                      <div style="transform: rotate(45deg); color: white; font-size: 16px;">📍</div>
                    </div>`,
                                        iconSize: [30, 30],
                                        iconAnchor: [15, 30],
                                    })

                                    return (
                                        <Marker
                                            key={property.property_id || index}
                                            position={[lat, lng]}
                                            icon={customIcon}
                                            eventHandlers={{
                                                click: () => handlePropertyClick(property),
                                            }}
                                        >
                                            <Popup>
                                                <div style={{ minWidth: '200px' }}>
                                                    <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1rem' }}>{property.title}</h3>
                                                    <p style={{ margin: '0 0 0.5rem 0', fontSize: '0.875rem', color: '#666' }}>{property.location}</p>
                                                    <p style={{ margin: '0 0 0.5rem 0', fontWeight: '600' }}>{property.price}</p>
                                                    {property.price_tag && (
                                                        <span style={{
                                                            padding: '0.25rem 0.5rem',
                                                            borderRadius: '4px',
                                                            fontSize: '0.75rem',
                                                            backgroundColor: `${color}20`,
                                                            color: color
                                                        }}>
                                                            {property.price_tag}
                                                        </span>
                                                    )}
                                                </div>
                                            </Popup>
                                        </Marker>
                                    )
                                })}
                            </MapContainer>
                        ) : (
                            <div className="map-empty">
                                <p>No properties found. Try adjusting your filters.</p>
                            </div>
                        )}
                    </div>

                    {/* Property Card Popup */}
                    {selectedProperty && (
                        <div className="property-popup">
                            <button className="close-popup" onClick={() => setSelectedProperty(null)}>
                                <X size={20} />
                            </button>
                            <div className="popup-content">
                                <div className="popup-header">
                                    <h3>{selectedProperty.title}</h3>
                                    <div className="popup-location">
                                        <MapPin size={16} />
                                        <span>{selectedProperty.location}</span>
                                    </div>
                                </div>

                                <div className="popup-price-section">
                                    <div className="price-main">
                                        <DollarSign size={20} />
                                        <span className="price-value">{selectedProperty.price}</span>
                                    </div>
                                    {selectedProperty.predicted_price && (
                                        <div className="price-comparison">
                                            <span>Predicted: {selectedProperty.predicted_price.toLocaleString()} EGP</span>
                                            {selectedProperty.price_discount_percent && (
                                                <span
                                                    className={`price-diff ${selectedProperty.price_discount_percent > 0 ? 'positive' : 'negative'
                                                        }`}
                                                >
                                                    {selectedProperty.price_discount_percent > 0 ? '+' : ''}
                                                    {selectedProperty.price_discount_percent.toFixed(1)}% vs predicted
                                                </span>
                                            )}
                                        </div>
                                    )}
                                </div>

                                {selectedProperty.explanation && (
                                    <div className="popup-ai-summary">
                                        <h4>AI Analysis</h4>
                                        <p>{selectedProperty.explanation}</p>
                                    </div>
                                )}

                                <div className="popup-metrics">
                                    <div className="metric-item">
                                        <TrendingUp size={18} />
                                        <div>
                                            <div className="metric-label">ROI</div>
                                            <div className="metric-value">
                                                {selectedProperty.roi_estimate ? `${selectedProperty.roi_estimate.toFixed(1)}%` : 'N/A'}
                                            </div>
                                        </div>
                                    </div>
                                    <div className="metric-item">
                                        <DollarSign size={18} />
                                        <div>
                                            <div className="metric-label">Cap Rate</div>
                                            <div className="metric-value">
                                                {selectedProperty.estimated_cap_rate
                                                    ? `${selectedProperty.estimated_cap_rate.toFixed(2)}%`
                                                    : 'N/A'}
                                            </div>
                                        </div>
                                    </div>
                                    {selectedProperty.estimated_annual_rent && (
                                        <div className="metric-item">
                                            <Home size={18} />
                                            <div>
                                                <div className="metric-label">Annual Rent</div>
                                                <div className="metric-value">
                                                    {selectedProperty.estimated_annual_rent.toLocaleString()} EGP
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>

                                <button
                                    className="btn-view-comps"
                                    onClick={() => {
                                        // Scroll to comparables panel
                                        document.querySelector('.comparables-panel')?.scrollIntoView({ behavior: 'smooth' })
                                    }}
                                >
                                    View Comparables
                                </button>
                            </div>
                        </div>
                    )}
                </div>

                {/* Comparables Panel */}
                <div className="comparables-panel">
                    <div className="comparables-header">
                        <h2>Comparables</h2>
                        {selectedProperty && (
                            <p className="comparables-subtitle">Similar to {selectedProperty.location}</p>
                        )}
                    </div>

                    {selectedProperty ? (
                        <div className="comparables-list">
                            {comparables.length > 0 ? (
                                comparables.map((comp, index) => (
                                    <div key={comp.property_id || index} className="comparable-card">
                                        <h4>{comp.title}</h4>
                                        <p className="comp-location">{comp.location}</p>
                                        <div className="comp-price">
                                            <span className="comp-price-value">{comp.price}</span>
                                            {comp.predicted_price && (
                                                <span className="comp-predicted">
                                                    Est: {comp.predicted_price.toLocaleString()} EGP
                                                </span>
                                            )}
                                        </div>
                                        {comp.price_tag && (
                                            <span
                                                className="comp-tag"
                                                style={{ backgroundColor: `${getPinColor(comp.price_tag)}20`, color: getPinColor(comp.price_tag) }}
                                            >
                                                {comp.price_tag}
                                            </span>
                                        )}
                                        {comp.roi_estimate && (
                                            <div className="comp-roi">ROI: {comp.roi_estimate.toFixed(1)}%</div>
                                        )}
                                    </div>
                                ))
                            ) : (
                                <div className="no-comps">Loading comparables...</div>
                            )}
                        </div>
                    ) : (
                        <div className="no-selection">
                            <p>Click on a property to see comparables</p>
                        </div>
                    )}

                    {/* Neighborhood Stats */}
                    {selectedProperty && (
                        <div className="neighborhood-stats">
                            <h3>Neighborhood Stats</h3>
                            <div className="stats-grid">
                                <div className="stat-item">
                                    <div className="stat-label">Avg Price</div>
                                    <div className="stat-value">4.2M EGP</div>
                                </div>
                                <div className="stat-item">
                                    <div className="stat-label">Avg Yield</div>
                                    <div className="stat-value">5.2%</div>
                                </div>
                                <div className="stat-item">
                                    <div className="stat-label">Market Trend</div>
                                    <div className="stat-value trend-up">↑ +3.2%</div>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>

            <Footer />
        </div>
    )
}

export default MapPage

