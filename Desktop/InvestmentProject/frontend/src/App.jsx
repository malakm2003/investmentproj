import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import HomePage from './components/HomePage'
import AgentChatPage from './components/AgentChatPage'
import MapPage from './components/MapPage'
import CalculatorPage from './components/CalculatorPage'
import LoginPage from './components/LoginPage'
import SignupPage from './components/SignupPage'
import ForgotPasswordPage from './components/ForgotPasswordPage'
import ProfilePage from './components/ProfilePage'
import CheckoutPage from './components/CheckoutPage'

function App() {
    return (
        <Router>
            <Routes>
                <Route path="/" element={<HomePage />} />
                <Route path="/agent" element={<AgentChatPage />} />
                <Route path="/map" element={<MapPage />} />
                <Route path="/calculator" element={<CalculatorPage />} />
                <Route path="/login" element={<LoginPage />} />
                <Route path="/signup" element={<SignupPage />} />
                <Route path="/forgot-password" element={<ForgotPasswordPage />} />
                <Route path="/profile" element={<ProfilePage />} />
                <Route path="/checkout" element={<CheckoutPage />} />
            </Routes>
        </Router>
    )
}

export default App
