import { useState, useEffect } from 'react'
import Sidebar from './components/Sidebar'
import WatchlistPanel from './components/WatchlistPanel'
import SignalCalendar from './components/SignalCalendar'
import Toast from './components/Toast'
import './App.css'

function App() {
  const [watchlist, setWatchlist] = useState([])
  const [signals, setSignals] = useState([])
  const [toastMessage, setToastMessage] = useState(null) // { message, type }

  const fetchWatchlist = async () => {
    try {
      const res = await fetch('/api/watchlist')
      const data = await res.json()
      setWatchlist(data.watchlist)
    } catch (err) {
      showToast('Failed to load watchlist', 'error')
    }
  }

  const fetchSignals = async () => {
    try {
      const res = await fetch('/api/signals')
      const data = await res.json()
      setSignals(data)
    } catch (err) {
      showToast('Failed to load signals', 'error')
    }
  }

  useEffect(() => {
    fetchWatchlist()
    fetchSignals()
  }, [])

  const showToast = (message, type = 'info') => {
    setToastMessage({ message, type })
    setTimeout(() => {
      setToastMessage(null)
    }, 4000)
  }

  return (
    <div className="app-container">
      <Sidebar 
        fetchWatchlist={fetchWatchlist} 
        fetchSignals={fetchSignals} 
        showToast={showToast} 
      />
      
      <main className="main-content">
        <div className="dashboard-grid">
          <WatchlistPanel 
            watchlist={watchlist} 
            fetchWatchlist={fetchWatchlist} 
            showToast={showToast} 
          />
          <SignalCalendar 
            signals={signals} 
            watchlist={watchlist} 
          />
        </div>
      </main>

      {toastMessage && (
        <Toast message={toastMessage.message} type={toastMessage.type} />
      )}
    </div>
  )
}

export default App
