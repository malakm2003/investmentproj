import React, { useState } from 'react'
import { advisorAPI, authAPI } from '../services/api'

const TestConnection = () => {
    const [status, setStatus] = useState('')
    const [result, setResult] = useState(null)

    const testHealth = async () => {
        try {
            const response = await advisorAPI.healthCheck()
            setStatus('✅ Health check passed')
            setResult(response)
        } catch (error) {
            setStatus('❌ Health check failed')
            setResult(error)
        }
    }

    const testAdvisor = async () => {
        try {
            const response = await advisorAPI.getRecommendations({
                query: 'Find properties in New Cairo'
            })
            setStatus('✅ Advisor endpoint works')
            setResult(response)
        } catch (error) {
            setStatus('❌ Advisor endpoint failed')
            setResult(error)
        }
    }

    const testAuth = async () => {
        try {
            // Test signup
            const signupResponse = await authAPI.signup('test@example.com', 'Test User', 'testpassword123')
            setStatus('✅ Auth signup works')
            setResult(signupResponse)
        } catch (error) {
            setStatus('❌ Auth signup failed (might be expected if user exists)')
            setResult(error)
        }
    }

    return (
        <div style={{ padding: '2rem', background: '#f5f5f5', margin: '2rem', borderRadius: '8px' }}>
            <h2>API Connection Test</h2>
            <div style={{ display: 'flex', gap: '1rem', marginBottom: '1rem' }}>
                <button onClick={testHealth}>Test Health</button>
                <button onClick={testAdvisor}>Test Advisor</button>
                <button onClick={testAuth}>Test Auth</button>
            </div>
            <div style={{ marginTop: '1rem' }}>
                <p><strong>Status:</strong> {status}</p>
                <pre style={{ background: 'white', padding: '1rem', borderRadius: '4px', overflow: 'auto' }}>
                    {JSON.stringify(result, null, 2)}
                </pre>
            </div>
        </div>
    )
}

export default TestConnection

