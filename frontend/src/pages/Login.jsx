import { useState } from 'react'
import api, { guardarToken } from '../api'

function Login({ onLogin, titulo = 'Café Andino', aviso = null, ruta = '/login/' }) {
  const [usuario, setUsuario] = useState('')
  const [clave, setClave] = useState('')
  const [error, setError] = useState(null)
  const [enviando, setEnviando] = useState(false)

  const enviar = async (e) => {
    e.preventDefault()
    setError(null)
    setEnviando(true)
    try {
      const { data } = await api.post(ruta, { username: usuario, password: clave })
      guardarToken(data.token)
      setClave('')
      onLogin(data)
    } catch (err) {
      const estado = err.response?.status
      setError(estado === 400 ? 'Usuario o contraseña incorrectos.'
        : estado === 403 ? (err.response.data.detail ?? 'Acceso denegado.')
          : 'No se pudo conectar con el servidor.')
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div className="contenedor">
      <form className="login" onSubmit={enviar}>
        <h1 className="titulo">{titulo}</h1>
        <p className="login-sub">Inicie sesión para continuar</p>
        {aviso && <p className="login-aviso">{aviso}</p>}
        <label>
          Usuario
          <input value={usuario} onChange={(e) => setUsuario(e.target.value)} autoComplete="username" autoFocus required />
        </label>
        <label>
          Contraseña
          <input type="password" value={clave} onChange={(e) => setClave(e.target.value)} autoComplete="current-password" required />
        </label>
        {error && <p className="login-error">{error}</p>}
        <button type="submit" className="boton" disabled={enviando}>
          {enviando ? 'Ingresando...' : 'Ingresar'}
        </button>
      </form>
    </div>
  )
}

export default Login
