import { useEffect, useState } from 'react'
import api from '../../api'
import { textoError } from './errores'

const VACIO = { nombre: '', precio: '', stock: '', categoria: '' }

function TablaProductos({ esAdmin }) {
  const [productos, setProductos] = useState([])
  const [categorias, setCategorias] = useState([])
  const [form, setForm] = useState(VACIO)
  const [mensaje, setMensaje] = useState(null)
  const [recarga, setRecarga] = useState(0)

  useEffect(() => {
    let activo = true
    Promise.all([api.get('/productos/'), api.get('/categorias/')])
      .then(([p, c]) => {
        if (!activo) return
        setProductos(p.data)
        setCategorias(c.data)
      })
      .catch((err) => activo && setMensaje({ tipo: 'error', texto: textoError(err) }))
    return () => { activo = false }
  }, [recarga])

  const cambiar = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const crear = async (e) => {
    e.preventDefault()
    try {
      await api.post('/productos/', { ...form, stock: Number(form.stock), categoria: Number(form.categoria) })
      setForm(VACIO)
      setMensaje({ tipo: 'ok', texto: 'Producto registrado.' })
      setRecarga((n) => n + 1)
    } catch (err) {
      setMensaje({ tipo: 'error', texto: textoError(err) })
    }
  }

  const eliminar = async (p) => {
    if (!window.confirm(`¿Eliminar "${p.nombre}"?`)) return
    try {
      await api.delete(`/productos/${p.id}/`)
      setMensaje({ tipo: 'ok', texto: 'Producto eliminado.' })
      setRecarga((n) => n + 1)
    } catch (err) {
      setMensaje({ tipo: 'error', texto: textoError(err) })
    }
  }

  return (
    <section>
      {mensaje && <p className={mensaje.tipo === 'ok' ? 'panel-ok' : 'login-error'}>{mensaje.texto}</p>}

      {esAdmin ? (
        <form className="panel-form" onSubmit={crear}>
          <input name="nombre" placeholder="Nombre" value={form.nombre} onChange={cambiar} required />
          <input name="precio" placeholder="Precio" type="number" step="0.01" value={form.precio} onChange={cambiar} required />
          <input name="stock" placeholder="Stock" type="number" value={form.stock} onChange={cambiar} required />
          <select name="categoria" value={form.categoria} onChange={cambiar} required>
            <option value="">Categoría</option>
            {categorias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
          <button type="submit" className="boton">Agregar producto</button>
        </form>
      ) : (
        <p className="vacio">Perfil operador: catálogo en modo lectura.</p>
      )}

      <table className="tabla">
        <thead>
          <tr><th>ID</th><th>Producto</th><th>Categoría</th><th>Precio</th><th>Stock</th>{esAdmin && <th>Acciones</th>}</tr>
        </thead>
        <tbody>
          {productos.map((p) => (
            <tr key={p.id}>
              <td>{p.id}</td>
              {/* React escapa el texto: un <script> guardado se muestra como texto */}
              <td>{p.nombre}</td>
              <td>{p.categoria_nombre}</td>
              <td>S/ {Number(p.precio).toFixed(2)}</td>
              <td>{p.stock}</td>
              {esAdmin && (
                <td><button type="button" className="boton peligro" onClick={() => eliminar(p)}>Eliminar</button></td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export default TablaProductos
