import { useEffect, useState } from 'react'
import './App.css'
import { borrarToken, obtenerToken } from './api'
import ProductosPage from './pages/ProductosPage'
import Login from './pages/Login'
import MisPedidos from './pages/MisPedidos'
import PanelUrbanTrend from './pages/PanelUrbanTrend'
import ListaPractica from './practica/ListaPractica'
import PanelMateriales from './components/PanelMateriales'
import Lab10 from './Lab10'

// Menú para navegar entre las vistas
const vistas = [
  { id: 'urbantrend', texto: 'Panel UrbanTrend (Lab 15)' },
  { id: 'cafe', texto: 'Café Andino (Lab 15)' },
  { id: 'productos', texto: 'Catálogo de Productos (Lab 14)' },
  { id: 'practica', texto: 'Parte 1 · Práctica' },
  { id: 'panel', texto: 'Parte 2 · Panel de insumos' },
  { id: 'lab10', texto: 'Laboratorio 10' },
]

function App() {
  const [vista, setVista] = useState('urbantrend')
  const [token, setToken] = useState(obtenerToken())
  const [aviso, setAviso] = useState(null)

  // api.js avisa con este evento cuando la API responde 401
  useEffect(() => {
    const alExpirar = () => {
      setToken(null)
      setAviso('La sesión expiró o el token no es válido. Inicie sesión nuevamente.')
    }
    window.addEventListener('sesion-expirada', alExpirar)
    return () => window.removeEventListener('sesion-expirada', alExpirar)
  }, [])

  // Login.jsx ya guardó el token en localStorage; aquí se actualiza el estado
  const iniciarSesion = (datos) => {
    setAviso(null)
    setToken(datos.token)
  }

  const cerrarSesion = () => {
    borrarToken()
    setToken(null)
    setAviso(null)
  }

  return (
    <>
      <nav className="menu">
        <span className="menu-marca">UrbanTrend</span>
        {vistas.map((v) => (
          <button
            key={v.id}
            type="button"
            className={vista === v.id ? 'activo' : ''}
            onClick={() => setVista(v.id)}
          >
            {v.texto}
          </button>
        ))}
      </nav>
      {vista === 'urbantrend' && (token
        ? <PanelUrbanTrend onSalir={cerrarSesion} />
        : <Login onLogin={iniciarSesion} aviso={aviso} titulo="Panel UrbanTrend" ruta="/panel/login/" />)}
      {vista === 'cafe' && (token
        ? <MisPedidos onSalir={cerrarSesion} />
        : <Login onLogin={iniciarSesion} aviso={aviso} />)}
      {vista === 'productos' && <ProductosPage />}
      {vista === 'practica' && <ListaPractica />}
      {vista === 'panel' && <PanelMateriales />}
      {vista === 'lab10' && <Lab10 />}
    </>
  )
}

export default App
