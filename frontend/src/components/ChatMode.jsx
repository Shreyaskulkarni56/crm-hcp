import { useState } from 'react'
import axios from 'axios'
import { useDispatch } from 'react-redux'
import { setFormData } from '../store'

const API = 'http://127.0.0.1:8000'

export default function ChatMode() {
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const dispatch = useDispatch()

    const sendMessage = async () => {
        if (!input.trim()) return
        const userMsg = { role: 'user', text: input }
        // console.log(userMsg)
        setMessages(prev => [...prev, userMsg])
        setInput('')
        setLoading(true)
        console.log(input)
        try {
            const res = await axios.post(`${API}/chat`, { message: input })
            const aiMsg = { role: 'ai', text: `${res.data.result}` }
            setMessages(prev => [...prev, aiMsg])
            
            // Sync with FormMode
            if (res.data.data && Object.keys(res.data.data).length > 0) {
                dispatch(setFormData(res.data.data))
            }
        } catch {
            setMessages(prev => [...prev, { role: 'ai', text: 'Something went wrong. Try again.' }])
        }
        setLoading(false)
    }

    return (
        <div className="chat-card">
            <div className="chat-card-header">
                <span>🤖</span>
                <h3>AI Assistant</h3>
            </div>
            <div className="chat-subtitle">Log Interaction details here via chat</div>

            <div className="chat-messages">
                {messages.length === 0 && (
                    <div className="chat-bubble ai">
                        Log interaction details here (e.g., "Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure") or ask for help.
                    </div>
                )}
                {messages.map((msg, i) => (
                    <div key={i} className={`chat-bubble ${msg.role}`}>{msg.text}</div>
                ))}
                {loading && <div className="chat-bubble ai">Thinking...</div>}
            </div>

            <div className="chat-input-area">
                <textarea
                    value={input}
                    onChange={e => setInput(e.target.value)}
                    placeholder="Describe Interaction..."
                />
                <button className="log-btn" onClick={sendMessage}>
                    A Log
                </button>
            </div>
        </div>
    )
}