import { useState } from 'react'
import './App.css'
import ProductosPage from './pages/ProductosPage'
import ListaPractica from './practica/ListaPractica'
import PanelMateriales from './components/PanelMateriales'
import Lab10 from './Lab10'

// Menú para navegar entre las vistas
const vistas = [
  { id: 'productos', texto: 'Catálogo de Productos (Lab 14)' },
  { id: 'practica', texto: 'Parte 1 · Práctica' },
  { id: 'panel', texto: 'Parte 2 · Panel de insumos' },
  { id: 'lab10', texto: 'Laboratorio 10' },
]

function App() {
  const [vista, setVista] = useState('productos')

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
      {vista === 'productos' && <ProductosPage />}
      {vista === 'practica' && <ListaPractica />}
      {vista === 'panel' && <PanelMateriales />}
      {vista === 'lab10' && <Lab10 />}
    </>
  )
}

export default App
