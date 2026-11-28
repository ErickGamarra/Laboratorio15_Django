import { useEffect, useState } from 'react'
import api from '../api'

function ProductosPage() {
  const [productos, setProductos] = useState([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const obtenerProductos = async () => {
      try {
        setCargando(true)
        setError(null)
        // Petición GET a la API de Django
        const respuesta = await api.get('/productos/')
        setProductos(respuesta.data)
      } catch (err) {
        console.error('Error al cargar productos desde la API:', err)
        setError('No se pudo conectar con el servidor de Django (Error de red o API caída).')
      } finally {
        setCargando(false)
      }
    }

    obtenerProductos()
  }, [])

  return (
    <div className="contenedor">
      <header style={{ marginBottom: '24px' }}>
        <h1 className="titulo">Catálogo de Productos · UrbanTrend</h1>
        <p style={{ color: '#64748b', fontSize: '0.95rem' }}>
          Vista de React conectada con la API de Django REST Framework (<code>GET /api/productos/</code>).
        </p>
      </header>

      {/* Estado: Cargando */}
      {cargando && (
        <div style={{ padding: '20px', background: '#f8fafc', borderRadius: '8px', color: '#0f766e', fontWeight: 600 }}>
          Cargando catálogo desde la API de Django...
        </div>
      )}

      {/* Estado: Error */}
      {error && !cargando && (
        <div style={{ padding: '16px', background: '#ffe4e6', color: '#be123c', borderRadius: '8px', fontWeight: 600 }}>
          {error}
        </div>
      )}

      {/* Estado: Vacío */}
      {!cargando && !error && productos.length === 0 && (
        <p className="vacio">No hay prendas registradas en el catálogo actualmente.</p>
      )}

      {/* Estado: Éxito (Mapeo con map() y key) */}
      {!cargando && !error && productos.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))', gap: '16px' }}>
          {productos.map((prod) => (
            <div key={prod.id} className="tarjeta" style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <span style={{ fontSize: '0.8rem', background: '#f1f5f9', color: '#475569', padding: '3px 8px', borderRadius: '4px', fontWeight: 600 }}>
                  {prod.categoria_nombre || 'Sin categoría'}
                </span>
                <span className={`etiqueta ${prod.stock === 0 ? 'agotado' : ''}`}>
                  {prod.stock > 0 ? `Stock: ${prod.stock}` : 'Agotado'}
                </span>
              </div>

              <h3 style={{ margin: '4px 0', fontSize: '1.1rem', color: '#1e293b' }}>{prod.nombre}</h3>
              
              <div style={{ marginTop: 'auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: '10px' }}>
                <span style={{ fontSize: '1.25rem', fontWeight: 700, color: '#0f766e' }}>
                  S/ {Number(prod.precio).toFixed(2)}
                </span>
                <button
                  type="button"
                  className="boton"
                  style={{ fontSize: '0.85rem', padding: '6px 12px' }}
                  disabled={prod.stock === 0}
                >
                  {prod.stock > 0 ? 'Comprar' : 'Sin stock'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default ProductosPage
