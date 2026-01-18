# Truchet Tile Solver

Ik heb dit met ChatGPT geschreven, sorry voor de onpersoonlijkheid!!!


## Vereisten (macOS)

### 1. Installeer Homebrew

Homebrew is een package manager voor macOS. Open Terminal en voer uit:

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Volg de instructies op het scherm. Na installatie moet je mogelijk Homebrew aan je PATH toevoegen (de installer vertelt je de exacte commando's).

### 2. Installeer Python 3.12+

```bash
brew install python@3.12
```

Verifieer de installatie:

```bash
python3.12 --version
```

### 3. Installeer Cairo (nodig voor SVG rendering)

```bash
brew install cairo pkg-config
```

### 4. Installeer Python Dependencies

Navigeer naar deze projectmap en installeer de benodigde packages:

```bash
cd /pad/naar/truchet
python3.12 -m pip install cairosvg pillow
```

Of maak een virtual environment (aanbevolen):

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install cairosvg pillow
```

## Programma Uitvoeren

```bash
./truchet     # Dit voert python3.12 truchet.py uit met eventuele opties
```

### Commandoregel Opties

- `-vis` - Toon visualisatie venster tijdens het oplossen
- `-plot` - Toon eindoplossing in een venster
- `-slow` - Vertraag de oplos-animatie
- `-silent` - Onderdruk voortgangsoutput
- `-paused` - Start in pauze-modus (druk op spatie om te hervatten)
- `-rnd` - Randomiseer tegelvolgorde
- `-alt` - Is langzamer

### Voorbeelden

```bash
# Los op en toon resultaat
./truchet -plot

# Los op met live visualisatie
./truchet -vis

# Los op met visualisatie en langzame animatie
./truchet -vis -slow
```

## Setup

Je kunt setup.py aanpassen om verschillende bordconfiguraties te laden. Zie de comments in setup.py voor details.

## Besturing

Wanneer visualisatie actief is:
- **Spatie** - Pauzeer/Hervat oplossen

## Probleemoplossing

Als je import errors krijgt, zorg dan dat je Python 3.12 gebruikt:

```bash
which python3.12
python3.12 -m pip list
```

Als Cairo installatie mislukt, probeer dan:

```bash
brew reinstall cairo pkg-config
```
