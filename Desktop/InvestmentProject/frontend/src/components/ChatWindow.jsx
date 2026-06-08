import React, { useState } from 'react'
import { Send, Loader2 } from 'lucide-react'
import './ChatWindow.css'

const ChatWindow = ({ query, setQuery, onSubmit, loading, error }) => {
    const [localQuery, setLocalQuery] = useState(query)

    const handleSubmit = (e) => {
        e.preventDefault()
        if (localQuery.trim() && !loading) {
            onSubmit(localQuery)
            setQuery(localQuery)
        }
    }

    return (
        <div className="chat-window">
            <form onSubmit={handleSubmit} className="chat-form">
                <div className="chat-input-container">
                    <input
                        type="text"
                        value={localQuery}
                        onChange={(e) => setLocalQuery(e.target.value)}
                        placeholder="Describe your investment goals... (e.g., 'Find profitable rentals in Maadi under 3M EGP')"
                        className="chat-input"
                        disabled={loading}
                    />
                    <button
                        type="submit"
                        className="chat-submit-btn"
                        disabled={loading || !localQuery.trim()}
                    >
                        {loading ? (
                            <>
                                <Loader2 className="icon-spin" size={20} />
                                <span className="loading-text">Processing...</span>
                            </>
                        ) : (
                            <Send size={20} />
                        )}
                    </button>
                </div>
                {loading && (
                    <div className="loading-message">
                        <p>🤖 AI is analyzing properties... This may take 30-120 seconds</p>
                        <p style={{ fontSize: '0.75rem', marginTop: '0.5rem', opacity: 0.8 }}>
                            Processing your query through our ML models and AI advisor
                        </p>
                    </div>
                )}
            </form>
        </div>
    )
}

export default ChatWindow

