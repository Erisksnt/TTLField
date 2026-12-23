// frontend/src/components/reports/AlertsTab.tsx
import { AlertTriangle, CheckCircle, Clock } from 'lucide-react'

interface AlertItem {
  id: string
  alert_type: string
  description: string | null
  severity: string
  triggered_at: string
  is_acknowledged: boolean
}

interface AlertsTabProps {
  data?: AlertItem[]
}

export default function AlertsTab({ data }: AlertsTabProps) {
  // Se não houver dados, exibe mensagem
  if (!data || data.length === 0) {
    return (
      <div className="text-center py-12 text-brand-text-muted">
        <p className="text-lg">Nenhum alerta encontrado para o período selecionado</p>
      </div>
    )
  }

  // Função para formatar a data/hora
  const formatTime = (isoString: string) => {
    const date = new Date(isoString)
    return date.toLocaleString('pt-BR', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  // Mapeamento de severidade para cores
  const severityColors: Record<string, string> = {
    critical: 'bg-brand-danger-soft text-brand-danger-text',
    high: 'bg-brand-warning-soft text-brand-warning-text',
    medium: 'bg-brand-warning-soft text-brand-warning-text',
    low: 'bg-brand-primary-soft-bg text-brand-primary-deep',
  }

  return (
    <div>
      <div className="bg-brand-primary-soft-bg border border-brand-primary-soft rounded-lg p-3 mb-4">
        <p className="text-sm text-brand-primary">
          <strong>📋 Histórico de alertas e eventos</strong> – {data.length} alerta(s) encontrado(s) no período selecionado.
        </p>
      </div>

      <div className="bg-brand-card rounded-lg border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-brand-page border-b">
              <tr>
                <th className="px-4 py-3 text-left text-sm font-semibold text-brand-text-main">Tipo</th>
                <th className="px-4 py-3 text-left text-sm font-semibold text-brand-text-main">Descrição</th>
                <th className="px-4 py-3 text-left text-sm font-semibold text-brand-text-main">Severidade</th>
                <th className="px-4 py-3 text-left text-sm font-semibold text-brand-text-main">Data/Hora</th>
                <th className="px-4 py-3 text-left text-sm font-semibold text-brand-text-main">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {data.map((alert) => (
                <tr key={alert.id} className="hover:bg-brand-page transition">
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4 text-brand-warning" />
                      <span className="text-sm font-medium">{alert.alert_type}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-sm text-brand-text-muted">
                    {alert.description || '—'}
                  </td>
                  <td className="px-4 py-3">
                    <span className={`text-xs px-2 py-1 rounded-full ${
                      severityColors[alert.severity.toLowerCase()] || 'bg-brand-page text-brand-text-muted'
                    }`}>
                      {alert.severity}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm text-brand-text-muted flex items-center gap-1">
                    <Clock className="w-3 h-3" />
                    {formatTime(alert.triggered_at)}
                  </td>
                  <td className="px-4 py-3">
                    {alert.is_acknowledged ? (
                      <span className="flex items-center gap-1 text-xs text-brand-success-text">
                        <CheckCircle className="w-3 h-3" /> Reconhecido
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 text-xs text-brand-danger-text">
                        <AlertTriangle className="w-3 h-3" /> Pendente
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}