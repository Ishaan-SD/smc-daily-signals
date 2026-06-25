import { useState } from 'react'

export default function SignalCalendar({ signals, watchlist }) {
  const [filterVal, setFilterVal] = useState('All')
  const [searchTerm, setSearchTerm] = useState('')

  let filteredData = signals

  if (filterVal !== 'All') {
    filteredData = filteredData.filter(s => s.ticker === filterVal)
  }

  if (searchTerm) {
    const term = searchTerm.toLowerCase()
    filteredData = filteredData.filter(s => 
      s.ticker.toLowerCase().includes(term) || 
      s.signal_type.toLowerCase().includes(term)
    )
  }

  return (
    <section className="panel glass-panel">
      <header className="panel-header">
        <h2 className="panel-title">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="panel-icon"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>
          Signal Calendar
        </h2>
        <div className="filter-group">
          <input 
            type="text" 
            placeholder="Search signals..." 
            className="search-input"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
          <label htmlFor="tickerFilter">Filter:</label>
          <select 
            id="tickerFilter" 
            value={filterVal}
            onChange={(e) => setFilterVal(e.target.value)}
          >
            <option value="All">All</option>
            {watchlist.map(t => (
              <option key={t} value={t}>{t.replace(/\.NS$|\.BO$/, '')}</option>
            ))}
          </select>
        </div>
      </header>
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Ticker</th>
              <th>Signal Type</th>
              <th>Price</th>
            </tr>
          </thead>
          <tbody>
            {filteredData.length === 0 ? (
              <tr><td colSpan="4" className="empty-state">No signals recorded. Run a market scan to fetch data.</td></tr>
            ) : (
              filteredData.map((sig, idx) => {
                const prefix = sig.ticker.endsWith('.NS') || sig.ticker.endsWith('.BO') ? '₹' : '$'
                const isBullish = sig.signal_type.includes('Bullish')
                return (
                  <tr key={idx}>
                    <td>{sig.date.split(' ')[0]}</td>
                    <td><strong>{sig.ticker.replace(/\.NS$|\.BO$/, '')}</strong></td>
                    <td>
                      <span style={{ color: isBullish ? 'var(--success-color)' : 'var(--danger-color)' }}>
                        {sig.signal_type}
                      </span>
                    </td>
                    <td>{prefix}{sig.price.toFixed(2)}</td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>
    </section>
  )
}
