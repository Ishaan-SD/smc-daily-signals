import { useState } from 'react'

export default function WatchlistPanel({ watchlist, fetchWatchlist, showToast }) {
  const [searchTerm, setSearchTerm] = useState('')
  const [tickerToDelete, setTickerToDelete] = useState(null)

  const confirmDelete = async () => {
    if (!tickerToDelete) return
    const ticker = tickerToDelete

    try {
      const res = await fetch(`/api/watchlist/${ticker}`, { method: 'DELETE' })
      if (res.ok) {
        showToast(`Removed ${ticker}`, 'success')
        fetchWatchlist()
      } else {
        throw new Error('Failed to delete')
      }
    } catch (err) {
      showToast(err.message, 'error')
    } finally {
      setTickerToDelete(null)
    }
  }

  const filteredWatchlist = watchlist.filter(t => 
    t.toLowerCase().includes(searchTerm.toLowerCase())
  )

  return (
    <section className="panel glass-panel">
      <header className="panel-header">
        <h2 className="panel-title">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="panel-icon"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path></svg>
          Current Watchlist
        </h2>
        <div className="header-actions">
          <input 
            type="text" 
            placeholder="Search watchlist..." 
            className="search-input"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
          <span className="badge">{filteredWatchlist.length}</span>
        </div>
      </header>
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Ticker</th>
              <th className="action-col">Action</th>
            </tr>
          </thead>
          <tbody>
            {filteredWatchlist.length === 0 ? (
              <tr><td colSpan="2" className="empty-state">No assets found.</td></tr>
            ) : (
              filteredWatchlist.map(ticker => (
                <tr key={ticker}>
                  <td><strong>{ticker.replace(/\.NS$|\.BO$/, '')}</strong></td>
                  <td className="action-col">
                    <button className="delete-btn" title="Remove" onClick={() => setTickerToDelete(ticker)}>
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path><line x1="10" y1="11" x2="10" y2="17"></line><line x1="14" y1="11" x2="14" y2="17"></line></svg>
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {tickerToDelete && (
        <div className="modal-overlay">
          <div className="modal-content glass-panel">
            <h3>Remove Asset</h3>
            <p>Are you sure you want to remove <strong>{tickerToDelete.replace(/\.NS$|\.BO$/, '')}</strong> from your watchlist?</p>
            <div className="modal-actions">
              <button className="btn secondary-btn" onClick={() => setTickerToDelete(null)}>Cancel</button>
              <button className="btn primary-btn danger-btn" onClick={confirmDelete}>Remove</button>
            </div>
          </div>
        </div>
      )}
    </section>
  )
}
