export default function StatusBadge({ children, type }) {
  const className = String(type || children).toLowerCase().replaceAll(' ', '-').replaceAll('–', '-')
  return <span className={`status-badge status-${className}`}>{children}</span>
}
