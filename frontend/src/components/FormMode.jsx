import { useState, useEffect } from 'react'
import axios from 'axios'
import { useSelector } from 'react-redux'

const API = 'http://127.0.0.1:8000'

export default function FormMode() {
    const [form, setForm] = useState({
        hcp_id: 1,
        rep_id: 1,
        interaction_date: '',
        interaction_time: '',
        interaction_type: 'Meeting',
        attendees: '',
        notes: '',
        materials: '',
        mode: 'form',
        summary: ''
    })

    const [success, setSuccess] = useState(false)
    const [loading, setLoading] = useState(false)
    const [hcps, setHcps] = useState([])
    
    // Listen to Redux store (populated by AI chat)
    const reduxFormData = useSelector(state => state.interaction.formData)
    
    // Sync AI extractions into the Form
    useEffect(() => {
        if (reduxFormData && Object.keys(reduxFormData).length > 0) {
            console.log("Redux data changed, updating form:", reduxFormData)
            
            const aiHcpId = reduxFormData.hcp_id ? Number(reduxFormData.hcp_id) : form.hcp_id
            
            // Magical UI trick: If the AI successfully created a totally new HCP, 
            // the React select box won't have it yet! Let's rapidly fetch the new list.
            if (aiHcpId && hcps.length > 0 && !hcps.find(h => h.id === aiHcpId)) {
                axios.get(`${API}/hcp`).then(res => setHcps(res.data)).catch(console.error)
            }
            
            setForm(prev => ({
                ...prev,
                hcp_id: aiHcpId,
                interaction_type: reduxFormData.interaction_type || prev.interaction_type,
                interaction_date: reduxFormData.interaction_date || prev.interaction_date,
                interaction_time: reduxFormData.interaction_time || prev.interaction_time,
                notes: reduxFormData.notes || prev.notes
            }))
        }
    }, [reduxFormData])

    // ✅ Auto-fill current date & time
    useEffect(() => {
        const now = new Date()

        const date = now.toISOString().split('T')[0]
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        const time = `${hours}:${minutes}`;

        setForm(prev => ({
            ...prev,
            interaction_date: date,
            interaction_time: time
        }))

        // Fetch HCPs from API
        axios.get(`${API}/hcp`)
            .then(res => {
                setHcps(res.data)
                // Default to the first HCP if none selected
                if (res.data.length > 0) {
                    setForm(prev => ({ ...prev, hcp_id: res.data[0].id }))
                }
            })
            .catch(err => console.error("Failed to fetch HCPs:", err))
    }, [])

    const handleChange = (e) => {
        setForm({
            ...form,
            [e.target.name]: e.target.value
        })
    }

    const handleSubmit = async () => {
        setLoading(true)

        try {
            const summaryRes = await axios.post(`${API}/ai-summary`, {
                text: form.notes
            })

            // ✅ Ensure time is always sent correctly
            const finalForm = {
                hcp_id: form.hcp_id,
                rep_id: form.rep_id,
                interaction_date: form.interaction_date,
                interaction_time: form.interaction_time || null,
                mode: 'form',
                notes: form.notes,
                summary: summaryRes.data.summary
            }

            console.log("Sending:", finalForm) // debug

            await axios.post(`${API}/interaction`, finalForm)

            setSuccess(true)
            setTimeout(() => setSuccess(false), 3000)

        } catch (err) {
            console.error("Error:", err)
        }

        setLoading(false)
    }

    return (
        <div className="form-card">
            <h2>Log HCP Interaction</h2>

            <div className="section-title">Interaction Details</div>

            <div className="form-row">
                <div className="form-group">
                    <label>HCP Name</label>
                    <select
                        name="hcp_id"
                        value={form.hcp_id}
                        onChange={handleChange}
                    >
                        {hcps.map(hcp => (
                            <option key={hcp.id} value={hcp.id}>
                                {hcp.name} - {hcp.specialization}
                            </option>
                        ))}
                    </select>
                </div>

                <div className="form-group">
                    <label>Interaction Type</label>
                    <select
                        name="interaction_type"
                        value={form.interaction_type}
                        onChange={handleChange}
                    >
                        <option>Meeting</option>
                        <option>Call</option>
                        <option>Email</option>
                        <option>Conference</option>
                    </select>
                </div>
            </div>

            <div className="form-row">
                <div className="form-group">
                    <label>Date</label>
                    <input
                        name="interaction_date"
                        type="date"
                        value={form.interaction_date}
                        onChange={handleChange}
                    />
                </div>

                <div className="form-group">
                    <label>Time</label>
                    <input
                        name="interaction_time"
                        type="time"
                        value={form.interaction_time || ""}
                        onChange={handleChange}
                    />
                </div>
            </div>

            <div className="form-group">
                <label>Attendees</label>
                <input
                    name="attendees"
                    value={form.attendees}
                    onChange={handleChange}
                />
            </div>

            <div className="form-group">
                <label>Topics Discussed</label>
                <textarea
                    name="notes"
                    value={form.notes}
                    onChange={handleChange}
                />
                <div className="voice-note">
                    🎤 Summarize from Voice Note (Requires Consent)
                </div>
            </div>

            <div className="section-title">
                Materials Shared / Samples Distributed
            </div>

            <div className="form-group">
                <label>Materials Shared</label>
                <div className="materials-empty">No materials added.</div>
                <button className="search-add-btn">🔍 Search/Add</button>
            </div>

            <div className="submit-row">
                <button
                    className="btn-primary"
                    onClick={handleSubmit}
                    disabled={loading}
                >
                    {loading ? 'Saving...' : 'Log Interaction'}
                </button>

                <button className="btn-secondary">Cancel</button>
            </div>

            {success && (
                <div className="success-msg">
                    ✅ Interaction logged successfully!
                </div>
            )}
        </div>
    )
}