// Convierte la respuesta de error de DRF en un texto para mostrar
export function textoError(err) {
  const r = err.response
  if (!r) return 'No se pudo conectar con el servidor.'
  if (r.status === 403) return r.data?.detail ?? 'No tiene permiso para esta acción.'
  if (r.status === 400 && r.data && typeof r.data === 'object') {
    return Object.entries(r.data)
      .map(([campo, msgs]) => `${campo}: ${[].concat(msgs).join(' ')}`)
      .join(' | ')
  }
  return `Error ${r.status}`
}
