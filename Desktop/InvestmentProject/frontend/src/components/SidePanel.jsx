import React, { useState } from 'react'
import { X, Filter, Target, TrendingUp, DollarSign, MapPin } from 'lucide-react'
import './SidePanel.css'

const SidePanel = ({
    savedGoals,
    onDeleteGoal,
    onLoadGoal,
    filters,
    onFiltersChange,
    selectedCount,
}) => {
    const [showFilters, setShowFilters] = useState(false)

    const neighborhoods = [
        'New Cairo',
        'Zamalek',
        'Maadi',
        'Heliopolis',
        'Nasr City',
        '6th October',
        'Sheikh Zayed',
        'Mokattam',
    ]

    const handleFilterChange = (key, value) => {
        onFiltersChange({
            ...filters,
            [key]: value,
        })
    }

    const handleNeighborhoodToggle = (neighborhood) => {
        const current = filters.neighborhoods || []
        const updated = current.includes(neighborhood)
            ? current.filter((n) => n !== neighborhood)
            : [...current, neighborhood]
        handleFilterChange('neighborhoods', updated)
    }

    return (
        <div className="side-panel">
            {/* Quick Actions */}
            <div className="panel-section">
                <h3 className="panel-title">
                    <Target size={20} />
                    Quick Actions
                </h3>
                <div className="quick-actions">
                    <button className="action-btn">
                        <TrendingUp size={18} />
                        Build Investment Plan
                    </button>
                    <button className="action-btn">
                        <DollarSign size={18} />
                        Evaluate Property
                    </button>
                    <button className="action-btn">
                        <MapPin size={18} />
                        View Comps
                    </button>
                </div>
            </div>

            {/* Saved Goals */}
            <div className="panel-section">
                <h3 className="panel-title">
                    <Target size={20} />
                    Saved Goals ({savedGoals.length})
                </h3>
                {savedGoals.length === 0 ? (
                    <p className="empty-state">No saved goals yet</p>
                ) : (
                    <div className="saved-goals-list">
                        {savedGoals.map((goal) => (
                            <div key={goal.id} className="saved-goal-item">
                                <button
                                    className="goal-text"
                                    onClick={() => onLoadGoal(goal)}
                                    title="Click to load"
                                >
                                    {goal.query}
                                </button>
                                <button
                                    className="delete-btn"
                                    onClick={() => onDeleteGoal(goal.id)}
                                    title="Delete"
                                >
                                    <X size={16} />
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>

            {/* Filters */}
            <div className="panel-section">
                <h3 className="panel-title">
                    <Filter size={20} />
                    Filters
                </h3>
                <div className="filters-content">
                    {/* Budget */}
                    <div className="filter-group">
                        <label>Budget (EGP)</label>
                        <div className="budget-inputs">
                            <input
                                type="number"
                                placeholder="Min"
                                value={filters.budgetMin || ''}
                                onChange={(e) =>
                                    handleFilterChange('budgetMin', e.target.value ? parseFloat(e.target.value) : null)
                                }
                                className="filter-input"
                            />
                            <span>to</span>
                            <input
                                type="number"
                                placeholder="Max"
                                value={filters.budgetMax || ''}
                                onChange={(e) =>
                                    handleFilterChange('budgetMax', e.target.value ? parseFloat(e.target.value) : null)
                                }
                                className="filter-input"
                            />
                        </div>
                    </div>

                    {/* Investment Type */}
                    <div className="filter-group">
                        <label>Investment Type</label>
                        <select
                            value={filters.investmentType}
                            onChange={(e) => handleFilterChange('investmentType', e.target.value)}
                            className="filter-select"
                        >
                            <option value="any">Any</option>
                            <option value="rental">Rental Income</option>
                            <option value="flip">Flip</option>
                            <option value="long_term">Long-term Hold</option>
                        </select>
                    </div>

                    {/* Risk Tolerance */}
                    <div className="filter-group">
                        <label>Risk Tolerance</label>
                        <select
                            value={filters.riskTolerance}
                            onChange={(e) => handleFilterChange('riskTolerance', e.target.value)}
                            className="filter-select"
                        >
                            <option value="low">Low</option>
                            <option value="medium">Medium</option>
                            <option value="high">High</option>
                        </select>
                    </div>

                    {/* Neighborhoods */}
                    <div className="filter-group">
                        <label>Preferred Neighborhoods</label>
                        <div className="neighborhoods-list">
                            {neighborhoods.map((neighborhood) => (
                                <button
                                    key={neighborhood}
                                    className={`neighborhood-chip ${filters.neighborhoods?.includes(neighborhood) ? 'active' : ''
                                        }`}
                                    onClick={() => handleNeighborhoodToggle(neighborhood)}
                                >
                                    {neighborhood}
                                </button>
                            ))}
                        </div>
                    </div>
                </div>
            </div>

            {/* Selected Properties Count */}
            {selectedCount > 0 && (
                <div className="panel-section selected-count">
                    <p>
                        <strong>{selectedCount}</strong> property{selectedCount !== 1 ? 'ies' : ''} selected
                    </p>
                </div>
            )}
        </div>
    )
}

export default SidePanel

