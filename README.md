# Von Neumann CPU in Conway's Game of Life

Proiect pentru materia *Advanced Problem Solving* (UBB AI, anul 1): simularea unei mașini de calcul cu arhitectură de bază von Neumann, construită din porți logice, sumatoare, registre pe 8 biți, ALU/EU, RAM și BIU, integrată cu Conway's Game of Life.

## Instalare (de la zero)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -e ".[dev]"