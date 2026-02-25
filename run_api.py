"""Script para ejecutar la API de pruebas automatizadas."""
import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("  API Automatizacion Pruebas - Contable Contador SQL 2026")
    print("=" * 60)
    print()
    print("  Documentacion: http://localhost:8000/docs")
    print("  Health check:  http://localhost:8000/health")
    print()
    print("=" * 60)
    print()

    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
