import React, { useState, useEffect, useRef } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { Menu, X, User, LogOut } from 'lucide-react'
import { authAPI } from '../services/auth'
import './Navbar.css'

const Navbar = ({ onGetStarted }) => {
    const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
    const [isAuthenticated, setIsAuthenticated] = useState(false)
    const [user, setUser] = useState(null)
    const [isScrolled, setIsScrolled] = useState(false)
    const [showUserDropdown, setShowUserDropdown] = useState(false)
    const navigate = useNavigate()
    const location = useLocation()
    const isHomePage = location.pathname === '/'
    const dropdownRef = useRef(null)

    useEffect(() => {
        const checkAuth = () => {
            const authenticated = authAPI.isAuthenticated()
            setIsAuthenticated(authenticated)
            if (authenticated) {
                const userData = authAPI.getStoredUser()
                setUser(userData)
            } else {
                setUser(null)
            }
        }

        checkAuth()
        // Listen for auth state changes
        window.addEventListener('auth-state-changed', checkAuth)
        window.addEventListener('storage', checkAuth)

        return () => {
            window.removeEventListener('auth-state-changed', checkAuth)
            window.removeEventListener('storage', checkAuth)
        }
    }, [])

    useEffect(() => {
        // Only track scroll on home page
        if (!isHomePage) {
            setIsScrolled(true) // Always show white navbar on non-home pages
            return
        }

        const handleScroll = () => {
            const scrollPosition = window.scrollY || window.pageYOffset
            setIsScrolled(scrollPosition > 10)
        }

        window.addEventListener('scroll', handleScroll)
        // Check initial scroll position
        handleScroll()

        return () => {
            window.removeEventListener('scroll', handleScroll)
        }
    }, [isHomePage])

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
                setShowUserDropdown(false)
            }
        }

        if (showUserDropdown) {
            document.addEventListener('mousedown', handleClickOutside)
        }

        return () => {
            document.removeEventListener('mousedown', handleClickOutside)
        }
    }, [showUserDropdown])

    const handleLogout = () => {
        authAPI.logout()
        setShowUserDropdown(false)
        navigate('/login')
    }

    return (
        <nav className={`navbar ${isScrolled ? 'scrolled' : ''} ${!isHomePage ? 'always-white' : ''}`}>
            <div className="navbar-container">
                <Link to="/" className="navbar-brand" onClick={() => setMobileMenuOpen(false)}>
                    <span className="brand-text">Investora</span>
                </Link>

                <div className={`navbar-menu ${mobileMenuOpen ? 'open' : ''}`}>
                    <Link to="/agent" className="nav-link" onClick={() => setMobileMenuOpen(false)}>AI Agent</Link>
                    <Link to="/map" className="nav-link" onClick={() => setMobileMenuOpen(false)}>Map</Link>
                    <Link to="/calculator" className="nav-link" onClick={() => setMobileMenuOpen(false)}>Calculator</Link>
                    {isAuthenticated && user ? (
                        <div
                            className="user-menu-container"
                            ref={dropdownRef}
                            onMouseEnter={() => setShowUserDropdown(true)}
                            onMouseLeave={() => setShowUserDropdown(false)}
                        >
                            <button
                                className="btn-nav-primary profile-button"
                                onClick={() => navigate('/profile')}
                            >
                                <User size={18} />
                                <span>{user.name || 'Profile'}</span>
                            </button>
                            {showUserDropdown && (
                                <div className="user-dropdown">
                                    <Link
                                        to="/profile"
                                        className="dropdown-item"
                                        onClick={() => {
                                            setShowUserDropdown(false)
                                            setMobileMenuOpen(false)
                                        }}
                                    >
                                        <User size={16} />
                                        <span>Profile</span>
                                    </Link>
                                    <button
                                        className="dropdown-item logout-item"
                                        onClick={handleLogout}
                                    >
                                        <LogOut size={16} />
                                        <span>Logout</span>
                                    </button>
                                </div>
                            )}
                        </div>
                    ) : (
                        <>
                            <Link to="/login" className="btn-nav-primary login-button" onClick={() => setMobileMenuOpen(false)}>
                                Login
                            </Link>
                            <Link to="/signup" className="btn-nav-primary" onClick={() => setMobileMenuOpen(false)}>
                                Get Started
                            </Link>
                        </>
                    )}
                </div>

                <button
                    className="mobile-menu-toggle"
                    onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                >
                    {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
                </button>
            </div>
        </nav>
    )
}

export default Navbar

