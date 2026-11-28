import { useEffect, useState } from 'react'
import api from '../api'
import TablaProductos from '../components/panel/TablaProductos'
import TablaVentas from '../components/panel/TablaVentas'

function PanelUrbanTrend({ onSalir }) {
  const [perfil, setPerfil] = useState(null)
  const [seccion, setSeccion] = useState('productos')
  const [error, setError] = useState(null)

  // El perfil (y el rol) se piden al servidor; no se confía en lo guardado en el navegador
  useEffect(() => {
    let activo = true
    api.get('/panel/perfil/')
      .then(({ data }) => activo && setPerfil(data))
      .catch((err) => {
        if (activo && err.response?.status === 403) setError('Su usuario no pertenece al panel de UrbanTrend.')
      })
    return () => { activo = false }
  }, [])

  const cerrarSesion = async () => {
    try {
      await api.post('/panel/logout/') // borra el token en Django
    } finally {
      onSalir() // borra el token y el estado en React
    }
  }

  if (error) {
    return (
      <div className="contenedor">
        <p className="login-error">{error}</p>
        <button type="button" className="boton peligro" onClick={onSalir}>Cerrar sesión</button>
      </div>
    )
  }
  if (!perfil) return <div className="contenedor"><p>Cargando perfil...</p></div>

  const esAdmin = perfil.rol === 'ADMIN'

  return (
    <div className="contenedor panel">
      <header className="cabecera-sesion">
        <div>
          <h1 className="titulo">Panel UrbanTrend</h1>
          <p className="login-sub">
            {perfil.nombre} · <span className={`etiqueta ${esAdmin ? '' : 'alerta'}`}>{perfil.rol_nombre}</span>
          </p>
        </div>
        <button type="button" className="boton peligro" onClick={cerrarSesion}>Cerrar sesión</button>
      </header>

      <nav className="panel-tabs">
        <button type="button" className={seccion === 'productos' ? 'activo' : ''} onClick={() => setSeccion('productos')}>Productos</button>
        <button type="button" className={seccion === 'ventas' ? 'activo' : ''} onClick={() => setSeccion('ventas')}>Ventas</button>
      </nav>

      {seccion === 'productos' && <TablaProductos esAdmin={esAdmin} />}
      {seccion === 'ventas' && <TablaVentas esAdmin={esAdmin} />}
    </div>
  )
}

export default PanelUrbanTrend
