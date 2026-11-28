import { useEffect, useState } from 'react'
import api from '../../api'
import { textoError } from './errores'

const SIGUIENTE = { PENDIENTE: 'PAGADO', PAGADO: 'ENVIADO', ENVIADO: 'ENTREGADO' }

function TablaVentas({ esAdmin }) {
  const [ventas, setVentas] = useState([])
  const [clientes, setClientes] = useState([])
  const [productos, setProductos] = useState([])
  const [form, setForm] = useState({ cliente: '', producto: '', cantidad: 1 })
  const [mensaje, setMensaje] = useState(null)
  const [recarga, setRecarga] = useState(0)

  useEffect(() => {
    let activo = true
    Promise.all([api.get('/ventas/'), api.get('/clientes/'), api.get('/productos/')])
      .then(([v, c, p]) => {
        if (!activo) return
        setVentas(v.data)
        setClientes(c.data)
        setProductos(p.data)
      })
      .catch((err) => activo && setMensaje({ tipo: 'error', texto: textoError(err) }))
    return () => { activo = false }
  }, [recarga])

  const ejecutar = async (accion, okTexto) => {
    try {
      await accion()
      setMensaje({ tipo: 'ok', texto: okTexto })
      setRecarga((n) => n + 1)
    } catch (err) {
      setMensaje({ tipo: 'error', texto: textoError(err) })
    }
  }

  const registrar = (e) => {
    e.preventDefault()
    // Solo se envían cliente, producto y cantidad: el total lo calcula Django
    ejecutar(() => api.post('/ventas/', {
      cliente: Number(form.cliente),
      items: [{ producto: Number(form.producto), cantidad: Number(form.cantidad) }],
    }), 'Venta registrada.')
  }

  return (
    <section>
      {mensaje && <p className={mensaje.tipo === 'ok' ? 'panel-ok' : 'login-error'}>{mensaje.texto}</p>}

      <form className="panel-form" onSubmit={registrar}>
        <select value={form.cliente} onChange={(e) => setForm({ ...form, cliente: e.target.value })} required>
          <option value="">Cliente</option>
          {clientes.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
        </select>
        <select value={form.producto} onChange={(e) => setForm({ ...form, producto: e.target.value })} required>
          <option value="">Producto</option>
          {productos.map((p) => <option key={p.id} value={p.id}>{p.nombre} (stock {p.stock})</option>)}
        </select>
        <input type="number" min="1" value={form.cantidad} onChange={(e) => setForm({ ...form, cantidad: e.target.value })} />
        <button type="submit" className="boton">Registrar venta</button>
      </form>

      <table className="tabla">
        <thead>
          <tr><th>N.º</th><th>Cliente</th><th>Estado</th><th>Total</th><th>Registrado por</th><th>Acciones</th></tr>
        </thead>
        <tbody>
          {ventas.map((v) => (
            <tr key={v.id}>
              <td>{v.id}</td>
              <td>{v.cliente_nombre}</td>
              <td><span className="etiqueta">{v.estado}</span></td>
              <td>S/ {Number(v.total).toFixed(2)}</td>
              <td>{v.registrado_por}</td>
              <td className="acciones">
                {SIGUIENTE[v.estado] && (
                  <button type="button" className="boton" onClick={() => ejecutar(
                    () => api.patch(`/ventas/${v.id}/`, { estado: SIGUIENTE[v.estado] }), 'Estado actualizado.')}>
                    Pasar a {SIGUIENTE[v.estado]}
                  </button>
                )}
                {esAdmin && (
                  <button type="button" className="boton peligro" onClick={() => window.confirm(`¿Eliminar la venta ${v.id}?`)
                    && ejecutar(() => api.delete(`/ventas/${v.id}/`), 'Venta eliminada.')}>
                    Eliminar
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {ventas.length === 0 && <p className="vacio">No hay ventas registradas por este usuario.</p>}
    </section>
  )
}

export default TablaVentas
