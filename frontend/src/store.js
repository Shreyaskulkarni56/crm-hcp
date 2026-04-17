import { configureStore, createSlice } from '@reduxjs/toolkit'

const interactionSlice = createSlice({
    name: 'interaction',
    initialState: {
        mode: 'form',
        chatMessages: [],
        formData: {
            hcp_id: '',
            rep_id: 1,
            interaction_date: '',
            mode: 'form',
            notes: '',
            summary: ''
        }
    },
    reducers: {
        setMode: (state, action) => {
            state.mode = action.payload
        },
        addChatMessage: (state, action) => {
            state.chatMessages.push(action.payload)
        },
        clearChat: (state) => {
            state.chatMessages = []
        },
        setFormData: (state, action) => {
            state.formData = { ...state.formData, ...action.payload }
        }
    }
})

export const { setMode, addChatMessage, clearChat, setFormData } = interactionSlice.actions

export const store = configureStore({
    reducer: {
        interaction: interactionSlice.reducer
    }
})