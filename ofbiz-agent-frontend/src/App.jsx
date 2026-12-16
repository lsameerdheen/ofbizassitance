import { useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import './App.css'
import Ofbiz_agent_chat from './ofbiz_agent_chat.tsx'

function App() {
  const [count, setCount] = useState(0)
  
  return (
    <Ofbiz_agent_chat/>   
  )
}

export default App
