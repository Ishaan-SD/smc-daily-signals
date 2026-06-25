export default function Toast({ message, type }) {
  if (!message) return null

  let typeClass = 'info'
  if (type === 'success') typeClass = 'success'
  if (type === 'error') typeClass = 'error'

  return (
    <div className={`toast show ${typeClass}`}>
      {message}
    </div>
  )
}
