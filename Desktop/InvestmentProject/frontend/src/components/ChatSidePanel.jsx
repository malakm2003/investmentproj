import React, { useState, useEffect } from 'react'
import { MessageSquare, Plus, Trash2, Loader2 } from 'lucide-react'
import { chatAPI } from '../services/api'
import { authAPI } from '../services/auth'
import './ChatSidePanel.css'

const ChatSidePanel = ({ currentChatId, onChatSelect, onNewChat }) => {
    const [chats, setChats] = useState([])
    const [loading, setLoading] = useState(true)
    const [isAuthenticated, setIsAuthenticated] = useState(false)

    useEffect(() => {
        checkAuthAndLoadChats()
    }, [])

    const checkAuthAndLoadChats = async () => {
        const authenticated = authAPI.isAuthenticated()
        setIsAuthenticated(authenticated)

        if (authenticated) {
            await loadChats()
        } else {
            setLoading(false)
        }
    }

    const loadChats = async () => {
        try {
            setLoading(true)
            const chatsData = await chatAPI.getChats()
            setChats(chatsData)
        } catch (error) {
            console.error('Failed to load chats:', error)
        } finally {
            setLoading(false)
        }
    }

    const handleNewChat = async () => {
        if (!isAuthenticated) {
            // If not authenticated, just create a new local chat
            onNewChat(null)
            return
        }

        try {
            const newChat = await chatAPI.createChat({ title: 'New Chat' })
            setChats([newChat, ...chats])
            onNewChat(newChat.id)
        } catch (error) {
            console.error('Failed to create chat:', error)
            // Fallback to local chat
            onNewChat(null)
        }
    }

    const handleChatSelect = async (chatId) => {
        if (!isAuthenticated) {
            return
        }

        try {
            const chat = await chatAPI.getChat(chatId)
            onChatSelect(chat)
        } catch (error) {
            console.error('Failed to load chat:', error)
        }
    }

    const handleDeleteChat = async (e, chatId) => {
        e.stopPropagation() // Prevent triggering chat select

        if (!isAuthenticated) {
            return
        }

        if (!window.confirm('Are you sure you want to delete this chat?')) {
            return
        }

        try {
            await chatAPI.deleteChat(chatId)
            setChats(chats.filter(chat => chat.id !== chatId))

            // If deleted chat was current, create a new one
            if (currentChatId === chatId) {
                handleNewChat()
            }
        } catch (error) {
            console.error('Failed to delete chat:', error)
        }
    }

    const formatDate = (dateString) => {
        const date = new Date(dateString)
        const now = new Date()
        const diffMs = now - date
        const diffMins = Math.floor(diffMs / 60000)
        const diffHours = Math.floor(diffMs / 3600000)
        const diffDays = Math.floor(diffMs / 86400000)

        if (diffMins < 1) return 'Just now'
        if (diffMins < 60) return `${diffMins}m ago`
        if (diffHours < 24) return `${diffHours}h ago`
        if (diffDays < 7) return `${diffDays}d ago`

        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    }

    if (!isAuthenticated) {
        return (
            <div className="chat-side-panel">
                <div className="chat-panel-header">
                    <h3>
                        <MessageSquare size={20} />
                        Chat History
                    </h3>
                </div>
                <div className="chat-panel-content">
                    <div className="auth-prompt">
                        <p>Sign in to save your chat history</p>
                        <button
                            className="new-chat-btn"
                            onClick={handleNewChat}
                        >
                            <Plus size={18} />
                            New Chat
                        </button>
                    </div>
                </div>
            </div>
        )
    }

    return (
        <div className="chat-side-panel">
            <div className="chat-panel-header">
                <h3>
                    <MessageSquare size={20} />
                    Chat History
                </h3>
                <button
                    className="new-chat-btn-icon"
                    onClick={handleNewChat}
                    title="New Chat"
                >
                    <Plus size={18} />
                </button>
            </div>

            <div className="chat-panel-content">
                {loading ? (
                    <div className="loading-state">
                        <Loader2 className="icon-spin" size={20} />
                        <span>Loading chats...</span>
                    </div>
                ) : chats.length === 0 ? (
                    <div className="empty-state">
                        <p>No chats yet</p>
                        <button
                            className="new-chat-btn"
                            onClick={handleNewChat}
                        >
                            <Plus size={18} />
                            Start New Chat
                        </button>
                    </div>
                ) : (
                    <div className="chats-list">
                        {chats.map((chat) => (
                            <div
                                key={chat.id}
                                className={`chat-item ${currentChatId === chat.id ? 'active' : ''}`}
                                onClick={() => handleChatSelect(chat.id)}
                            >
                                <div className="chat-item-content">
                                    <div className="chat-title">
                                        {chat.title || 'New Chat'}
                                    </div>
                                    <div className="chat-meta">
                                        <span className="chat-message-count">
                                            {chat.message_count || 0} messages
                                        </span>
                                        <span className="chat-date">
                                            {formatDate(chat.updated_at)}
                                        </span>
                                    </div>
                                </div>
                                <button
                                    className="delete-chat-btn"
                                    onClick={(e) => handleDeleteChat(e, chat.id)}
                                    title="Delete chat"
                                >
                                    <Trash2 size={14} />
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    )
}

export default ChatSidePanel





