import { useEffect, useState } from 'react'
import api from '../api'

function MisPedidos({ onSalir }) {
  const [pedidos, setPedidos] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(null)

  const [recarga, setRecarga] = useState(0)

  // GET de los pedidos del usuario; el token lo agrega el interceptor de api.js
  useEffect(() => {
    let activo = true
    api.get('/cafe/pedidos/')
      .then(({ data }) => {
        if (activo) setPedidos(data)
      })
      .catch((err) => {
        if (activo && err.response?.status !== 401) setError('No se pudieron cargar los pedidos.')
      })
      .finally(() => {
        if (activo) setCargando(false)
      })
    return () => { activo = false }
  }, [recarga])

  const actualizar = () => {
    setCargando(true)
    setError(null)
    setRecarga((n) => n + 1)
  }

  return (
    <div className="contenedor">
      <header className="cabecera-sesion">
        <h1 className="titulo">Mis pedidos · Café Andino</h1>
        <div>
          <button type="button" className="boton secundario" onClick={actualizar}>Actualizar</button>
          <button type="button" className="boton peligro" onClick={onSalir}>Cerrar sesión</button>
        </div>
      </header>

      {cargando && <p>Cargando pedidos...</p>}
      {error && <p className="login-error">{error}</p>}
      {!cargando && !error && pedidos.length === 0 && <p className="vacio">Aún no tiene pedidos.</p>}

      {!cargando && pedidos.length > 0 && (
        <table className="tabla">
          <thead>
            <tr><th>N.º</th><th>Producto</th><th>Cant.</th><th>Fecha</th><th>Estado</th><th>Total</th></tr>
          </thead>
          <tbody>
            {pedidos.map((p) => (
              <tr key={p.id}>
                <td>{p.id}</td>
                <td>{p.producto_nombre ?? '—'}</td>
                <td>{p.cantidad}</td>
                <td>{new Date(p.fecha).toLocaleString('es-PE')}</td>
                <td><span className="etiqueta">{p.estado}</span></td>
                <td>S/ {Number(p.total).toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}

export default MisPedidos
