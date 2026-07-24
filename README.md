# Tower Defense Game - README

Autor: Mateusz Waszczuk <br/>
Indeks: 193666

![Game Screenshot](/Tower_defense/screenshots/screenshot.png) *(Screenshot z gry - tryb Endless Conquest)*

## Opis gry

Tower Defense to strategiczna gra, w której gracz musi bronić swojej bazy przed falami przeciwników poprzez budowę i ulepszanie wież obronnych. Gracz zarządza ograniczonym budżetem, decydując gdzie i jakie wieże postawić, aby powstrzymać przeciwników przed dotarciem do końca ścieżki.

## Zasady gry

1. **Cel gry**: Powstrzymaj fale przeciwników przed dotarciem do końca ścieżki
2. **Mechanika**:
   - Dotarcie przeciwnika do końca ścieżki skutkuje przegraną
   - Zniszczenie przeciwników nagradzane jest monetami
   - Wieże automatycznie atakują przeciwników w swoim zasięgu, o ile na ich drodze nie stoją przeszkody (zamki, drzewa, góry)
   - Na przeszkodach nie jest możliwe postawienie wieży

## Możliwości gry

### Tryby gry
- **Standardowy**: Klasyczny tryb z określoną liczbą fal przeciwników
- **Endless Conquest**: Nieskończone fale o rosnącej trudności

### Typy wież
| Typ wieży | Koszt | Zasięg | Obrażenia | Szybkostrzelność |
|-----------|-------|--------|-----------|------------------|
| Basic     | 50    | 150    | 10        | Średnia          |
| Fast      | 75    | 100    | 5         | Wysoka           |
| Heavy     | 100   | 200    | 20        | Niska            |

### Typy przeciwników
| Typ przeciwnika | Zdrowie | Szybkość | Nagroda |
|-----------------|---------|----------|---------|
| Basic           | 50      | 1.0      | 20      |
| Fast            | 30      | 2.0      | 10      |
| Tank            | 100     | 0.5      | 30      |

## Sterowanie
- **Klawisze strzałek**: Poruszanie kursorem po planszy
- **Enter**: Budowa wybranej wieży w aktualnej pozycji kursora
- **Lewy przycisk myszy**: Ulepszenie istniejącej wieży
- **Przeciąganie myszą**: Alternatywna metoda budowy wież

## Spełnione wymagania
- QGraphicsScene – implementacja planszy gry (1 pkt)
- Losowo generowane ścieżki i przeszkody terenoweDziedziczenie po QGraphicsItem – armie i obiekty terenu jako oddzielne klasy (1 pkt)
- Interaktywność jednostek – wybór, rozwój, zmiana wyglądu na wyższych poziomach (1 pkt)
- Sterowanie armią z klawiatury (poruszanie, wybór akcji) (1 pkt)
- Alternatywne sterowanie przeciąganiem jednostek z automatycznym pathfindingiem (1 pkt)
- Zaciąganie grafik z pliku .rc (1 pkt)
- 3 typy przeciwników o różnych poziomach trudności (w moim przypadku są to typy: Basic, Fast oraz Tank) (3 pkt)
- Generowanie mapy z losowym układem terenu (wielkość konfigurowalna, np. 50x50) (2 pkt)
- Przeszkody wpływające na walkę – zamki, lasy, góry (modyfikacja ruchu i ataku) (3 pkt)
- Animacje jednostek i efektów walki (1 pkt)
- Tryb “Endless Conquest” – specjalny tryb przetrwania, w którym gracz musi jak najdłużej utrzymać swoje terytorium przeciwko niekończącym się falom wrogów. (1 pkt)
- Logger wyświetlający komunikaty na konsoli i w QTextEdit z rotującym logowaniem - logi zapisywane są do pliku logs/game.log (1 pkt)

**Łącznie: 17 pkt.**

## Drobne błędy
- Tuż przy niektórych fragmentach ścieżki nie da się postawić wieży


