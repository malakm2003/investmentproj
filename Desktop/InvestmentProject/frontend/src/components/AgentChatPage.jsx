import React, { useState, useEffect, useRef } from 'react'
import { Send, Loader2, Bot, User } from 'lucide-react'
import Navbar from './Navbar'
import Footer from './Footer'
import ChatSidePanel from './ChatSidePanel'
import { advisorAPI, chatAPI } from '../services/api'
import { authAPI } from '../services/auth'
import './AgentChatPage.css'

const AgentChatPage = () => {
    const [messages, setMessages] = useState([
        {
            id: 1,
            type: 'bot',
            content: "Hello! I'm your AI Real Estate Investment Advisor. How can I help you find the perfect investment property today?",
            timestamp: new Date(),
        }
    ])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [currentChatId, setCurrentChatId] = useState(null)
    const [isAuthenticated, setIsAuthenticated] = useState(false)
    const messagesEndRef = useRef(null)
    const chatContainerRef = useRef(null)
    const prevMessageCountRef = useRef(0)
    const shouldScrollRef = useRef(false)

    useEffect(() => {
        setIsAuthenticated(authAPI.isAuthenticated())
    }, [])

    useEffect(() => {
        // Only scroll if:
        // 1. Not the initial mount (prevMessageCountRef starts at 0, initial messages.length is 1)
        // 2. New messages were actually added (message count increased)
        const currentCount = messages.length
        const prevCount = prevMessageCountRef.current

        if (prevCount > 0 && currentCount > prevCount && shouldScrollRef.current) {
            scrollToBottom()
        }

        prevMessageCountRef.current = currentCount
        shouldScrollRef.current = false // Reset after checking
    }, [messages])

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    const handleChatSelect = (chat) => {
        // Convert chat messages to component format
        let formattedMessages = chat.messages.map((msg, index) => ({
            id: msg.id || index,
            type: msg.role === 'user' ? 'user' : 'bot',
            content: msg.content,
            timestamp: new Date(msg.created_at),
        }))

        // If no messages, add welcome message
        if (formattedMessages.length === 0) {
            formattedMessages = [{
                id: 1,
                type: 'bot',
                content: "Hello! I'm your AI Real Estate Investment Advisor. How can I help you find the perfect investment property today?",
                timestamp: new Date(),
            }]
        }

        setMessages(formattedMessages)
        setCurrentChatId(chat.id)
    }

    const handleNewChat = (chatId) => {
        setCurrentChatId(chatId)
        setMessages([
            {
                id: 1,
                type: 'bot',
                content: "Hello! I'm your AI Real Estate Investment Advisor. How can I help you find the perfect investment property today?",
                timestamp: new Date(),
            }
        ])
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!input.trim() || loading) return

        const userMessage = {
            id: Date.now(),
            type: 'user',
            content: input,
            timestamp: new Date(),
        }

        setMessages((prev) => [...prev, userMessage])
        shouldScrollRef.current = true // Enable scrolling for new user message
        const userInput = input
        setInput('')
        setLoading(true)

        try {
            // Include chat_id if we have one and user is authenticated
            const requestData = {
                query: userInput,
                ...(currentChatId && isAuthenticated && { chat_id: currentChatId })
            }
            const response = await advisorAPI.getRecommendations(requestData)

            if (response.success) {
                // Create bot response with recommendations
                let botContent = response.message + '\n\n'

                if (response.recommendations && response.recommendations.length > 0) {
                    botContent += '**Top Recommendations:**\n\n'
                    response.recommendations.slice(0, 5).forEach((prop, index) => {
                        botContent += `${index + 1}. **${prop.title}**\n`
                        botContent += `   Location: ${prop.location}\n`
                        botContent += `   Price: ${prop.price}\n`
                        if (prop.price_tag) {
                            botContent += `   Status: ${prop.price_tag}\n`
                        }
                        if (prop.roi_estimate) {
                            botContent += `   ROI: ${prop.roi_estimate.toFixed(1)}%\n`
                        }
                        if (prop.explanation) {
                            botContent += `   ${prop.explanation.substring(0, 100)}...\n`
                        }
                        botContent += '\n'
                    })
                }

                if (response.action_steps && response.action_steps.length > 0) {
                    botContent += '\n**Next Steps:**\n'
                    response.action_steps.forEach((step, index) => {
                        botContent += `${index + 1}. ${step.step}\n`
                    })
                }

                const botMessage = {
                    id: Date.now() + 1,
                    type: 'bot',
                    content: botContent,
                    timestamp: new Date(),
                    recommendations: response.recommendations,
                }

                setMessages((prev) => [...prev, botMessage])
                shouldScrollRef.current = true // Enable scrolling for bot response
            } else {
                const errorMessage = {
                    id: Date.now() + 1,
                    type: 'bot',
                    content: response.message || 'I apologize, but I encountered an error. Please try rephrasing your query.',
                    timestamp: new Date(),
                }
                setMessages((prev) => [...prev, errorMessage])
                shouldScrollRef.current = true // Enable scrolling for error message
            }
        } catch (error) {
            const errorMessage = {
                id: Date.now() + 1,
                type: 'bot',
                content: `I apologize, but I encountered an error: ${error.detail || error.message || 'Unknown error'}. Please try again.`,
                timestamp: new Date(),
            }
            setMessages((prev) => [...prev, errorMessage])
            shouldScrollRef.current = true // Enable scrolling for error message
        } finally {
            setLoading(false)
        }
    }

    const handleGetStarted = () => {
        window.location.href = '/'
    }

    const formatTime = (date) => {
        return new Date(date).toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit'
        })
    }

    return (
        <div className="agent-chat-page">
            <Navbar onGetStarted={handleGetStarted} />

            <div className="chat-page-layout">
                <ChatSidePanel
                    currentChatId={currentChatId}
                    onChatSelect={handleChatSelect}
                    onNewChat={handleNewChat}
                />

                <div className="chat-page-container">
                    <div className="chat-header">
                        <div className="chat-header-content">
                            <div className="bot-avatar">
                                <Bot size={24} />
                            </div>
                            <div>
                                <h1>AI Investment Advisor</h1>
                                <p>Ask me anything about real estate investments</p>
                            </div>
                        </div>
                    </div>

                    <div className="chat-messages" ref={chatContainerRef}>
                        {messages.map((message) => (
                            <div
                                key={message.id}
                                className={`message ${message.type === 'user' ? 'user-message' : 'bot-message'}`}
                            >
                                <div className="message-avatar">
                                    {message.type === 'user' ? (
                                        <User size={20} />
                                    ) : (
                                        <Bot size={20} />
                                    )}
                                </div>
                                <div className="message-content">
                                    <div className="message-text">
                                        {message.content.split('\n').map((line, index) => (
                                            <React.Fragment key={index}>
                                                {line}
                                                {index < message.content.split('\n').length - 1 && <br />}
                                            </React.Fragment>
                                        ))}
                                    </div>
                                    <div className="message-time">{formatTime(message.timestamp)}</div>
                                </div>
                            </div>
                        ))}

                        {loading && (
                            <div className="message bot-message">
                                <div className="message-avatar">
                                    <Bot size={20} />
                                </div>
                                <div className="message-content">
                                    <div className="message-text typing-indicator">
                                        <Loader2 className="icon-spin" size={16} />
                                        <span>Analyzing properties...</span>
                                    </div>
                                </div>
                            </div>
                        )}

                        <div ref={messagesEndRef} />
                    </div>

                    <div className="chat-input-area">
                        <form onSubmit={handleSubmit} className="chat-form">
                            <input
                                type="text"
                                value={input}
                                onChange={(e) => setInput(e.target.value)}
                                placeholder="Ask about properties, ROI, neighborhoods, investment strategies..."
                                className="chat-input"
                                disabled={loading}
                            />
                            <button
                                type="submit"
                                className="chat-send-btn"
                                disabled={loading || !input.trim()}
                            >
                                {loading ? (
                                    <Loader2 className="icon-spin" size={20} />
                                ) : (
                                    <Send size={20} />
                                )}
                            </button>
                        </form>
                    </div>
                </div>
            </div>

            <Footer />
        </div>
    )
}

export default AgentChatPage

