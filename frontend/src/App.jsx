import { useDispatch, useSelector } from 'react-redux'
import { setMode } from './store'
import './App.css'
import FormMode from './components/FormMode'
import ChatMode from './components/ChatMode'
import './App.css'

function App() {
  return (
    <div className="app">
      <div className="header">
        <h1>CRM — HCP Module</h1>
      </div>
      <div className="main-layout">
        <FormMode />
        <ChatMode />
      </div>
    </div>
  )
}

export default App