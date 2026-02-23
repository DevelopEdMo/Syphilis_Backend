#!/bin/bash

# Script para configurar la base de datos local
# Asegúrate de que MySQL esté corriendo y que hayas creado la base de datos 'gestapp' en phpMyAdmin

echo "=== Configuración de Base de Datos Local ==="
echo ""
echo "PASO 1: Crea la base de datos 'gestapp' en phpMyAdmin si aún no existe"
echo "   - Abrir http://localhost/phpmyadmin"
echo "   - Crear una nueva base de datos llamada 'gestapp'"
echo "   - Collation: utf8mb4_unicode_ci"
echo ""
read -p "Ya base de datos(s/n): " respuesta

if [ "$respuesta" != "s" ] && [ "$respuesta" != "S" ]; then
    echo "Por favor crea la base de datos primero y luego ejecuta este script de nuevo."
    exit 1
fi

echo ""
echo "PASO 2: Inicializando Flask-Migrate..."
export FLASK_APP=./src/app.py

# Intentar con pipenv primero
if command -v pipenv &> /dev/null; then
    pipenv run flask db init
    echo ""
    echo "PASO 3: Creando migración inicial..."
    pipenv run flask db migrate -m "Initial migration"
    echo ""
    echo "PASO 4: Aplicando migraciones a la base de datos..."
    pipenv run flask db upgrade
else
    echo "pipenv no encontrado. Intentando con python directamente..."
    # Si hay un venv, activarlo
    if [ -d "venv" ]; then
        source venv/bin/activate
        flask db init
        echo ""
        echo "PASO 3: Creando migración inicial..."
        flask db migrate -m "Initial migration"
        echo ""
        echo "PASO 4: Aplicando migraciones a la base de datos..."
        flask db upgrade
    else
        echo "No se encontró pipenv ni venv. Por favor ejecuta manualmente:"
        echo "  flask db init"
        echo "  flask db migrate -m 'Initial migration'"
        echo "  flask db upgrade"
    fi
fi

echo ""
echo "=== ¡Configuración completada! ==="
echo "Ahora puedes ejecutar el servidor con:"
echo "  pipenv run flask --debug run -h 0.0.0.0"
echo "o"
echo "  ./bootstrap.sh"
