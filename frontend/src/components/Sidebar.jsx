import { useState, useEffect } from 'react'

export default function Sidebar({ fetchWatchlist, fetchSignals, showToast }) {
  const [email, setEmail] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [ticker, setTicker] = useState('')
  const [assetType, setAssetType] = useState('Indian Stock (NSE)')
  const [isAdding, setIsAdding] = useState(false)

  useEffect(() => {
    fetch('/api/settings/receiverEmail')
      .then(res => res.json())
      .then(data => {
        if (data.value) {
          setEmail(data.value)
        }
      })
      .catch(err => console.error("Failed to load email", err))
  }, [])

  const saveEmailToDb = (newEmail) => {
    fetch('/api/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ key: 'receiverEmail', value: newEmail })
    }).catch(err => console.error("Failed to save email", err))
  }

  const handleRunScan = async () => {
    setIsLoading(true)
    try {
      const res = await fetch('/api/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email.trim() || null })
      })
      const data = await res.json()
      
      if (res.ok) {
        showToast(`Scan complete! Found ${data.signals_found} signals.`, data.signals_found > 0 ? 'success' : 'info')
        fetchSignals()
      } else {
        throw new Error(data.detail || 'Scan failed')
      }
    } catch (err) {
      showToast(err.message, 'error')
    } finally {
      setIsLoading(false)
    }
  }

  const handleAddAsset = async () => {
    if (!ticker.trim()) {
      showToast('Please enter a ticker symbol', 'error')
      return
    }

    setIsAdding(true)
    try {
      const res = await fetch('/api/watchlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ticker: ticker.trim(), asset_class: assetType })
      })
      const data = await res.json()
      
      if (res.ok) {
        showToast(data.message, 'success')
        setTicker('')
        fetchWatchlist()
      } else {
        throw new Error(data.detail || 'Failed to add ticker')
      }
    } catch (err) {
      showToast(err.message, 'error')
    } finally {
      setIsAdding(false)
    }
  }

  return (
    <aside className="sidebar">
      <div className="logo">
        <span className="icon">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="url(#gradient)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <defs>
              <linearGradient id="gradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor="#60a5fa" />
                <stop offset="100%" stopColor="#a78bfa" />
              </linearGradient>
            </defs>
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
          </svg>
        </span>
        <h1>SMC Tracker</h1>
      </div>
      
      <div className="sidebar-section">
        <h2>Alert Settings</h2>
        <div className="input-group">
          <label htmlFor="emailInput">Receiver Email</label>
          <input 
            type="email" 
            id="emailInput" 
            placeholder="friend@example.com" 
            value={email}
            onChange={(e) => {
              setEmail(e.target.value)
              saveEmailToDb(e.target.value)
            }}
          />
        </div>
        <button className="btn primary-btn" onClick={handleRunScan} disabled={isLoading}>
          <span className="btn-text" style={{ display: isLoading ? 'none' : 'flex' }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ marginRight: '6px' }}><polygon points="5 3 19 12 5 21 5 3"></polygon></svg>
            Run Market Scan Now
          </span>
          {isLoading && <span className="loader"></span>}
        </button>
      </div>
      
      <div className="divider"></div>
      
      <div className="sidebar-section">
        <h2>Add New Asset</h2>
        <div className="input-group">
          <label>Asset Type</label>
          <div className="radio-group">
            <label>
              <input type="radio" name="assetType" value="Indian Stock (NSE)" checked={assetType === 'Indian Stock (NSE)'} onChange={(e) => setAssetType(e.target.value)} /> NSE
            </label>
            <label>
              <input type="radio" name="assetType" value="Indian Stock (BSE)" checked={assetType === 'Indian Stock (BSE)'} onChange={(e) => setAssetType(e.target.value)} /> BSE
            </label>
            <label>
              <input type="radio" name="assetType" value="Other" checked={assetType === 'Other'} onChange={(e) => setAssetType(e.target.value)} /> Other
            </label>
          </div>
        </div>
        <div className="input-group">
          <label htmlFor="tickerInput">Ticker Symbol</label>
          <input 
            type="text" 
            id="tickerInput" 
            placeholder="e.g., INFY"
            value={ticker}
            onChange={(e) => setTicker(e.target.value)}
          />
        </div>
        <button className="btn secondary-btn" onClick={handleAddAsset} disabled={isAdding}>
          {isAdding ? 'Adding...' : 'Add to Watchlist'}
        </button>
      </div>
    </aside>
  )
}
