// frontend/src/pages/LoginPage.tsx
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/auth'

export default function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [errors, setErrors] = useState<{ [key: string]: string }>({})
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)

  const validateForm = () => {
    const newErrors: { [key: string]: string } = {}
    
    if (!email.trim()) {
      newErrors.email = 'E-mail é obrigatório'
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      newErrors.email = 'E-mail inválido'
    }
    
    if (!password) {
      newErrors.password = 'Senha é obrigatória'
    }
    
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    e.stopPropagation()
    
    if (!validateForm()) {
      return
    }
    
    setErrors({})
    
    try {
      setIsLoading(true)
      await login(email.trim(), password)
      navigate('/')
    } catch (error: any) {
      console.error('Erro no login:', error.response?.data)
      
      if (error.response?.status === 401) {
        setErrors({ 
          email: 'E-mail ou senha incorretos',
          password: 'E-mail ou senha incorretos'
        })
      } else if (error.response?.data?.detail) {
        const detail = error.response.data.detail
        if (typeof detail === 'string') {
          setErrors({ email: detail, password: detail })
        }
      } else {
        setErrors({ email: 'Erro ao fazer login', password: 'Erro ao fazer login' })
      }
    } finally {
      setIsLoading(false)
    }
  }
  
  return (
      <div
        className="relative min-h-screen w-full bg-brand-page flex items-center justify-center p-4 bg-contain bg-center bg-no-repeat"
        style={{ backgroundImage: "url('/bg-clientes.png')" }}
      >
        <div className="relative z-10 bg-brand-card rounded-brandCard shadow-2xl w-full max-w-md p-8">
          {/* LOGO - caminho absoluto */}
          <div className="flex justify-center mb-6">
            <img
              src="/totallinks-logo-menu.png"
              alt="Total Links Tracker"
              className="h-18 w-auto"
            />
          </div>

          <p className="text-brand-text-muted text-center mb-6">
            Plataforma de Rastreamento Operacional
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-brand-text-body mb-1">
                E-mail
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => {
                  setEmail(e.target.value)
                  if (errors.email) setErrors({ ...errors, email: '' })
                }}
                className={`w-full px-4 py-2 border rounded-brandInput focus:ring-2 focus:ring-brand-primary-light focus:border-transparent outline-none ${
                  errors.email ? 'border-brand-danger' : 'border-brand-border'
                }`}
                placeholder="seu@email.com"
              />
              {errors.email && (
                <p className="text-brand-danger-text text-xs mt-1">{errors.email}</p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-brand-text-body mb-1">
                Senha
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => {
                  setPassword(e.target.value)
                  if (errors.password) setErrors({ ...errors, password: '' })
                }}
                className={`w-full px-4 py-2 border rounded-brandInput focus:ring-2 focus:ring-brand-primary-light focus:border-transparent outline-none ${
                  errors.password ? 'border-brand-danger' : 'border-brand-border'
                }`}
                placeholder="••••••••"
              />
              {errors.password && (
                <p className="text-brand-danger-text text-xs mt-1">{errors.password}</p>
              )}
            </div>

            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-brand-primary-light hover:bg-brand-primary-hover text-white font-semibold py-2 px-4 rounded-brandPill transition disabled:opacity-50"
            >
              {isLoading ? 'Entrando...' : 'Entrar'}
            </button>
          </form>
        </div>
      </div>
    )
}