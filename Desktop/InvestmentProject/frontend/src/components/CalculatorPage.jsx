import React, { useState, useEffect } from 'react'
import { Calculator, TrendingUp, DollarSign, Calendar, Percent, Home } from 'lucide-react'
import Navbar from './Navbar'
import Footer from './Footer'
import './CalculatorPage.css'

const CalculatorPage = () => {
    const [inputs, setInputs] = useState({
        propertyPrice: '',
        monthlyRent: '',
        maintenanceCost: '',
        taxesFees: '',
        occupancyRate: 100,
        interestRate: '',
        downPayment: '',
        loanAmount: '',
    })

    const [results, setResults] = useState(null)
    const [yearlyReturns, setYearlyReturns] = useState([])

    useEffect(() => {
        calculateResults()
    }, [inputs])

    const calculateResults = () => {
        const price = parseFloat(inputs.propertyPrice) || 0
        const rent = parseFloat(inputs.monthlyRent) || 0
        const maintenance = parseFloat(inputs.maintenanceCost) || 0
        const taxes = parseFloat(inputs.taxesFees) || 0
        const occupancy = parseFloat(inputs.occupancyRate) || 100
        const interest = parseFloat(inputs.interestRate) || 0
        const downPayment = parseFloat(inputs.downPayment) || 0
        const loanAmount = parseFloat(inputs.loanAmount) || 0

        if (price === 0 || rent === 0) {
            setResults(null)
            setYearlyReturns([])
            return
        }

        // Annual calculations
        const annualRent = rent * 12 * (occupancy / 100)
        const annualMaintenance = maintenance * 12
        const annualTaxes = taxes * 12
        const annualExpenses = annualMaintenance + annualTaxes

        // Mortgage calculations
        let annualMortgagePayment = 0
        if (loanAmount > 0 && interest > 0) {
            const monthlyRate = interest / 100 / 12
            const numPayments = 30 * 12 // 30-year loan
            const monthlyPayment =
                (loanAmount * monthlyRate * Math.pow(1 + monthlyRate, numPayments)) /
                (Math.pow(1 + monthlyRate, numPayments) - 1)
            annualMortgagePayment = monthlyPayment * 12
        }

        // Net income
        const netOperatingIncome = annualRent - annualExpenses
        const netCashFlow = netOperatingIncome - annualMortgagePayment

        // Cap rate
        const capRate = (netOperatingIncome / price) * 100

        // Cash-on-cash return
        const cashOnCash = downPayment > 0 ? (netCashFlow / downPayment) * 100 : 0

        // Break-even years
        const breakEvenYears = price > 0 && netCashFlow > 0 ? price / netCashFlow : null

        // 5-year returns projection
        const returns = []
        let cumulativeReturn = 0
        for (let year = 1; year <= 5; year++) {
            cumulativeReturn += netCashFlow
            returns.push({
                year,
                annualReturn: netCashFlow,
                cumulativeReturn,
            })
        }
        setYearlyReturns(returns)

        setResults({
            capRate,
            netAnnualIncome: netOperatingIncome,
            netCashFlow,
            cashOnCash,
            breakEvenYears,
            annualRent,
            annualExpenses,
            annualMortgagePayment,
        })
    }

    const handleInputChange = (field, value) => {
        setInputs((prev) => ({
            ...prev,
            [field]: value,
        }))
    }

    const handleGetStarted = () => {
        window.location.href = '/'
    }

    return (
        <div className="calculator-page">
            <Navbar onGetStarted={handleGetStarted} />

            <div className="calculator-container">
                <div className="calculator-header">
                    <div className="header-icon">
                        <Calculator size={32} />
                    </div>
                    <h1>Rental Yield Calculator</h1>
                    <p>Analyze your rental investment potential with detailed ROI calculations</p>
                </div>

                <div className="calculator-content">
                    {/* Inputs Column */}
                    <div className="calculator-inputs">
                        <div className="inputs-card">
                            <h2>Property Details</h2>

                            <div className="input-group">
                                <label>
                                    <DollarSign size={18} />
                                    Property Price (EGP)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.propertyPrice}
                                    onChange={(e) => handleInputChange('propertyPrice', e.target.value)}
                                    placeholder="e.g., 5000000"
                                    className="calculator-input"
                                />
                            </div>

                            <div className="input-group">
                                <label>
                                    <Home size={18} />
                                    Monthly Rent (EGP)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.monthlyRent}
                                    onChange={(e) => handleInputChange('monthlyRent', e.target.value)}
                                    placeholder="e.g., 15000"
                                    className="calculator-input"
                                />
                            </div>

                            <div className="input-group">
                                <label>
                                    <DollarSign size={18} />
                                    Monthly Maintenance Cost (EGP)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.maintenanceCost}
                                    onChange={(e) => handleInputChange('maintenanceCost', e.target.value)}
                                    placeholder="e.g., 500"
                                    className="calculator-input"
                                />
                            </div>

                            <div className="input-group">
                                <label>
                                    <DollarSign size={18} />
                                    Monthly Taxes & Fees (EGP)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.taxesFees}
                                    onChange={(e) => handleInputChange('taxesFees', e.target.value)}
                                    placeholder="e.g., 300"
                                    className="calculator-input"
                                />
                            </div>

                            <div className="input-group">
                                <label>
                                    <Percent size={18} />
                                    Occupancy Rate (%)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.occupancyRate}
                                    onChange={(e) => handleInputChange('occupancyRate', e.target.value)}
                                    placeholder="100"
                                    min="0"
                                    max="100"
                                    className="calculator-input"
                                />
                                <small>Expected occupancy percentage (default: 100%)</small>
                            </div>

                            <div className="divider" />

                            <h3>Financing (Optional)</h3>

                            <div className="input-group">
                                <label>
                                    <DollarSign size={18} />
                                    Down Payment (EGP)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.downPayment}
                                    onChange={(e) => handleInputChange('downPayment', e.target.value)}
                                    placeholder="e.g., 1000000"
                                    className="calculator-input"
                                />
                            </div>

                            <div className="input-group">
                                <label>
                                    <DollarSign size={18} />
                                    Loan Amount (EGP)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.loanAmount}
                                    onChange={(e) => handleInputChange('loanAmount', e.target.value)}
                                    placeholder="e.g., 4000000"
                                    className="calculator-input"
                                />
                            </div>

                            <div className="input-group">
                                <label>
                                    <Percent size={18} />
                                    Interest Rate (%)
                                </label>
                                <input
                                    type="number"
                                    value={inputs.interestRate}
                                    onChange={(e) => handleInputChange('interestRate', e.target.value)}
                                    placeholder="e.g., 8.5"
                                    step="0.1"
                                    className="calculator-input"
                                />
                                <small>Annual interest rate for mortgage</small>
                            </div>
                        </div>
                    </div>

                    {/* Results Column */}
                    <div className="calculator-results">
                        {results ? (
                            <>
                                <div className="results-card">
                                    <h2>Investment Metrics</h2>

                                    <div className="metrics-grid">
                                        <div className="metric-card primary">
                                            <div className="metric-icon">
                                                <Percent size={24} />
                                            </div>
                                            <div className="metric-content">
                                                <div className="metric-label">Cap Rate</div>
                                                <div className="metric-value">{results.capRate.toFixed(2)}%</div>
                                                <div className="metric-description">Annual return on property value</div>
                                            </div>
                                        </div>

                                        <div className="metric-card">
                                            <div className="metric-icon">
                                                <DollarSign size={24} />
                                            </div>
                                            <div className="metric-content">
                                                <div className="metric-label">Net Annual Income</div>
                                                <div className="metric-value">
                                                    {results.netAnnualIncome.toLocaleString()} EGP
                                                </div>
                                                <div className="metric-description">After expenses, before mortgage</div>
                                            </div>
                                        </div>

                                        {inputs.downPayment > 0 && (
                                            <div className="metric-card">
                                                <div className="metric-icon">
                                                    <TrendingUp size={24} />
                                                </div>
                                                <div className="metric-content">
                                                    <div className="metric-label">Cash-on-Cash Return</div>
                                                    <div className="metric-value">{results.cashOnCash.toFixed(2)}%</div>
                                                    <div className="metric-description">Return on down payment</div>
                                                </div>
                                            </div>
                                        )}

                                        <div className="metric-card">
                                            <div className="metric-icon">
                                                <DollarSign size={24} />
                                            </div>
                                            <div className="metric-content">
                                                <div className="metric-label">Net Cash Flow</div>
                                                <div className="metric-value">
                                                    {results.netCashFlow.toLocaleString()} EGP/year
                                                </div>
                                                <div className="metric-description">After all expenses and mortgage</div>
                                            </div>
                                        </div>

                                        {results.breakEvenYears && (
                                            <div className="metric-card">
                                                <div className="metric-icon">
                                                    <Calendar size={24} />
                                                </div>
                                                <div className="metric-content">
                                                    <div className="metric-label">Break-Even Period</div>
                                                    <div className="metric-value">{results.breakEvenYears.toFixed(1)} years</div>
                                                    <div className="metric-description">Time to recover investment</div>
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </div>

                                <div className="results-card">
                                    <h2>Annual Breakdown</h2>
                                    <div className="breakdown">
                                        <div className="breakdown-item">
                                            <span className="breakdown-label">Annual Rent</span>
                                            <span className="breakdown-value">{results.annualRent.toLocaleString()} EGP</span>
                                        </div>
                                        <div className="breakdown-item">
                                            <span className="breakdown-label">Annual Expenses</span>
                                            <span className="breakdown-value negative">
                                                -{results.annualExpenses.toLocaleString()} EGP
                                            </span>
                                        </div>
                                        {results.annualMortgagePayment > 0 && (
                                            <div className="breakdown-item">
                                                <span className="breakdown-label">Mortgage Payment</span>
                                                <span className="breakdown-value negative">
                                                    -{results.annualMortgagePayment.toLocaleString()} EGP
                                                </span>
                                            </div>
                                        )}
                                        <div className="breakdown-item total">
                                            <span className="breakdown-label">Net Cash Flow</span>
                                            <span className="breakdown-value">
                                                {results.netCashFlow.toLocaleString()} EGP
                                            </span>
                                        </div>
                                    </div>
                                </div>

                                <div className="results-card">
                                    <h2>5-Year Returns Projection</h2>
                                    <div className="returns-chart">
                                        {yearlyReturns.map((returnData) => (
                                            <div key={returnData.year} className="chart-bar-container">
                                                <div className="chart-bar-wrapper">
                                                    <div
                                                        className="chart-bar"
                                                        style={{
                                                            height: `${(returnData.cumulativeReturn / yearlyReturns[4].cumulativeReturn) * 100}%`,
                                                        }}
                                                    />
                                                </div>
                                                <div className="chart-label">
                                                    <div className="chart-year">Year {returnData.year}</div>
                                                    <div className="chart-value">
                                                        {returnData.cumulativeReturn.toLocaleString()} EGP
                                                    </div>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </>
                        ) : (
                            <div className="results-placeholder">
                                <Calculator size={48} />
                                <h3>Enter property details to see calculations</h3>
                                <p>Fill in the form on the left to get instant ROI analysis</p>
                            </div>
                        )}
                    </div>
                </div>
            </div>

            <Footer />
        </div>
    )
}

export default CalculatorPage

